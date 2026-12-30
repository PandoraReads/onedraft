"""CLI front door for the local Motion review service."""

import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

COMMANDS = {"motion-search", "motion-inspect", "motion-try", "motion-apply", "motion-adoptions", "motion-export"}


class LocalOnly(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        return None


def add_commands(add):
    search = add("motion-search", "按画面描述检索版式，与素材库使用同一排序")
    search.add_argument("query")
    search.add_argument("--intent", default="")
    search.add_argument("--capability", default="")
    inspect = add("motion-inspect", "读取版式字段、示例与可用动作")
    inspect.add_argument("layout")
    inspect.add_argument("--style")
    inspect.add_argument("--aspect", choices=("16x9", "9x16", "3x4"), default="16x9")
    inspect.add_argument("--example")
    trial = add("motion-try", "用真实句子或字段试配，生成浏览器确认页")
    trial.add_argument("project")
    trial.add_argument("line")
    trial.add_argument("layout")
    trial.add_argument("config", help="包含 data 等字段的 JSON 文件。用 - 从标准输入读取")
    apply = add("motion-apply", "在用户明确确认后应用同一次试配")
    apply.add_argument("receipt")
    apply.add_argument("--confirm", required=True, action="store_true", help="用户已经确认采用此次试配")
    history = add("motion-adoptions", "查看已确认应用的动效记录")
    history.add_argument("--project")
    history.add_argument("--layout")
    export = add("motion-export", "导出内置动效源码和离线示例")
    export.add_argument("layout")
    export.add_argument("output", type=Path, help="新 ZIP 文件路径")
    export.add_argument("--style")
    export.add_argument("--aspect", choices=("16x9", "9x16", "3x4"), default="16x9")
    export.add_argument("--version", help="只导出指定的源码版本")
    for parser in (search, inspect, trial, apply, history, export):
        parser.add_argument("--port", type=int, help="运行中的本机工作台端口")


def call(args):
    port = args.port if args.port is not None else int(os.environ.get("OC_PORT", "8766"))
    if not 0 < port < 65536:
        raise ValueError("端口无效")
    origin = f"http://127.0.0.1:{port}"
    path = "/api/" + ("layout-search" if args.cmd == "motion-search" else args.cmd)
    data, query = None, {}
    if args.cmd == "motion-search":
        query = {"q": args.query, "intent": args.intent, "capability": args.capability}
    if args.cmd == "motion-inspect":
        query = {k: getattr(args, k) for k in ("layout", "style", "aspect", "example") if getattr(args, k)}
    if args.cmd == "motion-adoptions":
        query = {k: getattr(args, k) for k in ("project", "layout") if getattr(args, k)}
    if args.cmd == "motion-export":
        if args.output.suffix.lower() != ".zip":
            raise ValueError("源码导出路径须以 .zip 结尾")
        query = {k: getattr(args, k) for k in ("layout", "style", "aspect", "version") if getattr(args, k)}
    if args.cmd == "motion-try":
        data = json.loads(
            sys.stdin.read() if args.config == "-" else Path(args.config).read_text(encoding="utf-8")
        )
        if not isinstance(data, dict) or data.keys() - {"data", "events", "style", "clip", "mode"}:
            raise ValueError("试配配置须包含 data，并可选 events、style、clip、mode")
        data = {**data, "project": args.project, "line": args.line, "layout": args.layout}
    if args.cmd == "motion-apply":
        data = {"receipt": args.receipt, "confirm": args.confirm}
    url = origin + path + ("?" + urlencode(query) if query else "")
    req = Request(
        url, json.dumps(data).encode() if data is not None else None, {"Content-Type": "application/json"}
    )
    opener = build_opener(ProxyHandler({}), LocalOnly())
    try:
        with opener.open(req, timeout=40) as response:
            if args.cmd == "motion-export":
                if response.headers.get_content_type() != "application/zip":
                    raise ValueError("工作台未返回 ZIP")
                bundle = response.read()
                with args.output.open("xb") as output:
                    output.write(bundle)
                return {"path": str(args.output.resolve()), "bytes": len(bundle)}
            result = json.load(response)
    except HTTPError as error:
        try:
            body = json.load(error)
        except ValueError:
            body = {}
        raise ValueError(body.get("error") or f"工作台请求失败（{error.code}）") from error
    except (URLError, TimeoutError) as error:
        raise ValueError(f"无法访问本机工作台 {origin}，请启动 OneDraft 或指定 --port") from error
    return {
        k: origin + v if k in ("preview", "review") and v.startswith("/") else v for k, v in result.items()
    }
