"""配音（12-11 接入 MiniMax）。
配置：配置目录里 media_config.json 的 "minimax"（设置页「素材与配音」里填）。
  {"key": "...", "model": "speech-2.8-hd", "base_url": "https://api.minimaxi.com/v1/t2a_v2",
   "voices": [{"id": "音色 ID", "name": "叫法", "note": "适合什么"}], "default_voice": "音色 ID"}
synthesize(text, voice, out_path) -> {"audio": out_path, "chars": 字数}
只调 t2a_v2 这一个接口（MiniMax 标准接口），不会自动换别的付费服务。字幕时间由工作台的转写再对一遍。
"""
import json, os, sys, urllib.request, urllib.error
from pathlib import Path

_WB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workbench")
if _WB not in sys.path: sys.path.insert(0, _WB)
import od_paths as OP

CONF = OP.CONF_DIR / "media_config.json"
# MiniMax 常用系统音色（设置页里可以试听、可以换成自己的复刻音色 ID）
PRESETS = [
    {"id": "male-qn-jingying", "name": "精英青年", "note": "干练、讲干货"},
    {"id": "male-qn-qingse", "name": "青涩青年", "note": "轻松、年轻"},
    {"id": "presenter_male", "name": "男主持", "note": "正式、播报感"},
    {"id": "female-yujie", "name": "御姐", "note": "沉稳、有态度"},
    {"id": "female-chengshu", "name": "成熟女性", "note": "温和、讲方法"},
    {"id": "female-shaonv", "name": "少女", "note": "活泼、生活化"},
    {"id": "presenter_female", "name": "女主持", "note": "正式、清晰"},
]
SAMPLE_TEXT = "我见过太多聪明人，卡在「再准备准备」这四个字上。今天只做十分钟能做完的那一步。"


class NotConfigured(RuntimeError): pass
class TTSError(RuntimeError): pass


def cfg():
    c = {}
    try: c = (json.loads(CONF.read_text(encoding="utf-8")) or {}).get("minimax") or {}
    except Exception: pass
    c.setdefault("model", "speech-2.8-hd"); c.setdefault("base_url", "https://api.minimaxi.com/v1/t2a_v2")
    return c


def synthesize(text: str, voice: str, out_path: str, provider: str = "minimax", speed: float = 1.0) -> dict:
    if provider != "minimax": raise NotConfigured(f"未知配音服务：{provider}")
    c = cfg()
    if not c.get("key"): raise NotConfigured("MiniMax 还没接入：到「常用设置 → 素材与配音」里填 MiniMax 的 API Key")
    voice = voice or c.get("default_voice")
    if not voice: raise NotConfigured("还没选配音音色：到「常用设置 → 素材与配音」里试听后设一个默认音色")
    text = (text or "").strip()
    if not text: raise TTSError("没有要配音的文字")
    if len(text) > 9500: raise TTSError(f"文字太长（{len(text)} 字），一次最多 9500 字")
    body = {"model": c["model"], "text": text, "stream": False, "language_boost": "Chinese",
            "voice_setting": {"voice_id": voice, "speed": float(speed), "vol": 1, "pitch": 0},
            "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "mp3", "channel": 1}}
    url = c["base_url"] + (("&" if "?" in c["base_url"] else "?") + "GroupId=" + c["group_id"] if c.get("group_id") else "")
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {c['key']}"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: j = json.loads(r.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        raise TTSError(f"MiniMax 报错 {e.code}：{e.read().decode('utf-8', 'ignore')[:200]}")
    except urllib.error.URLError as e:
        raise TTSError(f"连不上 MiniMax：{e.reason}")
    br = j.get("base_resp") or {}
    if br.get("status_code") not in (0, None):
        code, msg = br.get("status_code"), br.get("status_msg", "")
        hint = {1004: "Key 不对", 1008: "账户余额或套餐额度不足", 2013: "参数不对（音色 ID 可能填错了）", 1002: "请求太频繁"}.get(code, "")
        raise TTSError(f"MiniMax 返回错误 {code}：{msg}{'（' + hint + '）' if hint else ''}")
    hexa = ((j.get("data") or {}).get("audio") or "")
    if not hexa: raise TTSError("MiniMax 没返回音频")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_bytes(bytes.fromhex(hexa))
    return {"audio": out_path, "chars": (j.get("extra_info") or {}).get("usage_characters") or len(text)}


def script_text(lines, pause=0.35):
    """导演稿 / 口播稿的句子 → 一段配音文字，句间加 MiniMax 的停顿标记。"""
    ts = [l.get("text", "").strip() for l in lines if l.get("text") and l.get("text").strip() not in ("—", "-")]
    return f"<#{pause}#>".join(ts)
