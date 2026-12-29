"""Run an explicitly approved image batch on the configured workbench connection."""
import base64
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import cover_batch


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError("生图连接返回了重定向，请核对设置中的接口地址")


def connection():
    import media
    cfg = media.config().get("ai_image") or {}
    base = str(cfg.get("base_url") or "").strip().rstrip("/")
    model = str(cfg.get("model") or "").strip()
    key = str(cfg.get("key") or "").strip()
    url = urlsplit(base)
    if not (key and model and url.hostname and url.scheme in ("http","https")) or url.username or url.password or url.query or url.fragment:
        raise ValueError("请在素材与配音中配置生图连接、模型和密钥，或直接导入封面")
    if url.scheme!="https" and url.hostname not in ("localhost","127.0.0.1","::1"):
        raise ValueError("请为远程生图连接配置 HTTPS 地址")
    return {"connection":base,"model":model},key


def run_job(job_path,approved,on_progress=None):
    path = Path(job_path)
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows = cover_batch.items(doc["items"],approved["sizes"])
    out = path.parent.parent/"out"/path.stem
    out.mkdir(parents=True,exist_ok=True)
    for index,item in enumerate(rows,1):
        current,key = connection()
        if any(approved.get(k)!=v for k,v in current.items()):
            raise ValueError("生图连接已变，请重新确认")
        if on_progress:
            on_progress(f"正在生成第 {index}/{len(rows)} 张封面")
        endpoint = current["connection"]
        if not endpoint.endswith("/images/generations"):
            endpoint += "/images/generations"
        payload = {"model":current["model"],"n":1,"size":item["size"],"prompt":item["prompt"]}
        req = Request(endpoint,data=json.dumps(payload).encode(),method="POST",
                      headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
        try:
            with build_opener(NoRedirect()).open(req,timeout=300) as response:
                result = json.loads(response.read(24*1024*1024))
            data = result["data"][0].get("b64_json")
            if not data:
                raise ValueError("生图接口需返回内嵌图片 b64_json")
            im = cover_batch.image(base64.b64decode(data,validate=True))
            if im.size!=tuple(map(int,item["size"].split("x"))):
                raise ValueError("生图服务返回的画幅与确认值不符")
            im.save(out/(item["id"]+".png"))
        except (KeyError,TypeError,IndexError,OSError,ValueError) as exc:
            raise ValueError(f"第 {index} 张封面未完成，已停止后续请求。请检查连接、额度、画幅及 b64_json 返回格式") from exc
