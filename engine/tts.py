"""多平台配音（12-11 接入 MiniMax，12-24 扩展支持 OpenAI 兼容 / Fish Audio / 火山引擎 / ElevenLabs / Edge TTS）。
配置：配置目录里 media_config.json 的 "tts_provider" 和各平台同名的那一块（设置页「素材与配音」里填；配置目录见 workbench/od_paths.py）
  "tts_provider": "minimax" | "openai" | "fish" | "volc" | "elevenlabs" | "edge"   用哪个平台给「配音 + 素材」项目配音
  "minimax":    {"key", "model", "base_url", "voices": [{"id", "name", "note"}], "default_voice"}
  "openai":     {"key", "model", "base_url", "voices": [...], "default_voice"}      任何 OpenAI 兼容的 /v1/audio/speech 接口
  "fish":       {"key", "model", "base_url", "voices": [...], "default_voice"}      音色 ID 填 Fish 的 reference_id
  "volc":       {"key", "app_id", "cluster", "base_url", "voices": [...], "default_voice"}   key 填 Access Token
  "elevenlabs": {"key", "model", "base_url", "voices": [...], "default_voice"}
  "edge":       {"voices": [...], "default_voice"}   免费，不用 Key；本机要先装 edge-tts（pip install edge-tts）
synthesize(text, voice, out_path, provider=None, speed=1.0) -> {"audio": out_path, "chars": 字数, "provider": 平台}
只用当前选定的那一个平台，不会自动换别的付费服务。字幕时间由工作台的转写再对一遍。
"""
import base64, json, os, shutil, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

_WB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workbench")
if _WB not in sys.path: sys.path.insert(0, _WB)
import od_paths as OP

CONF = OP.CONF_DIR / "media_config.json"
# MiniMax 常用系统音色（设置页里可以试听、可以换成自己的复刻音色 ID；保持向后兼容）
PRESETS = [
    {"id": "male-qn-jingying", "name": "精英青年", "note": "干练、讲干货"},
    {"id": "male-qn-qingse", "name": "青涩青年", "note": "轻松、年轻"},
    {"id": "presenter_male", "name": "男主持", "note": "正式、播报感"},
    {"id": "female-yujie", "name": "御姐", "note": "沉稳、有态度"},
    {"id": "female-chengshu", "name": "成熟女性", "note": "温和、讲方法"},
    {"id": "female-shaonv", "name": "少女", "note": "活泼、生活化"},
    {"id": "presenter_female", "name": "女主持", "note": "正式、清晰"},
]

PROVIDER_PRESETS = {
    "minimax": PRESETS,
    "openai": [
        {"id": "alloy", "name": "Alloy", "note": "中性、清晰"},
        {"id": "echo", "name": "Echo", "note": "男声、平稳"},
        {"id": "fable", "name": "Fable", "note": "温和、叙述感"},
        {"id": "onyx", "name": "Onyx", "note": "低沉、磁性男声"},
        {"id": "nova", "name": "Nova", "note": "明亮、自然女声"},
        {"id": "shimmer", "name": "Shimmer", "note": "轻快、柔和女声"},
    ],
    "fish": [
        {"id": "7f92f8afb8ec43bf81429cc1c9199cb1", "name": "通用中文女声", "note": "自然口播（可在下方填自己的 reference_id）"},
    ],
    "volc": [
        {"id": "BV001_streaming", "name": "通用女声", "note": "清晰自然"},
        {"id": "BV002_streaming", "name": "通用男声", "note": "稳重干货"},
        {"id": "BV700_streaming", "name": "灿灿", "note": "活泼亲切"},
        {"id": "zh_female_qingxin_moon_bigtts", "name": "清新女声（大模型）", "note": "口语感强"},
        {"id": "zh_male_beijingxiaoye_emo_v2_mars_bigtts", "name": "北京小爷（大模型）", "note": "有态度"},
    ],
    "elevenlabs": [
        {"id": "21m00Tcm4TlvDq8ikWAM", "name": "Rachel", "note": "自然英文女声"},
        {"id": "EXAVITQu4vr4xnSDxMaL", "name": "Bella", "note": "温和叙述女声"},
        {"id": "pNInz6obpgDQGcFmaJgB", "name": "Adam", "note": "低沉英文男声"},
    ],
    "edge": [
        {"id": "zh-CN-XiaoxiaoNeural", "name": "晓晓（女）", "note": "微软免费 · 温和自然"},
        {"id": "zh-CN-YunxiNeural", "name": "云希（男）", "note": "微软免费 · 阳光口播"},
        {"id": "zh-CN-YunjianNeural", "name": "云健（男）", "note": "微软免费 · 沉稳解说"},
        {"id": "zh-CN-XiaoyiNeural", "name": "晓伊（女）", "note": "微软免费 · 轻快活泼"},
        {"id": "zh-HK-HiuGaaiNeural", "name": "曉佳（粤语女）", "note": "微软免费 · 粤语"},
        {"id": "en-US-JennyNeural", "name": "Jenny（英文女）", "note": "微软免费 · 美式英文"},
    ],
}

PROVIDER_META = [
    {"id": "minimax", "name": "MiniMax", "key_url": "https://platform.minimaxi.com/user-center/basic-information/interface-key",
     "default_model": "speech-2.8-hd", "default_url": "https://api.minimaxi.com/v1/t2a_v2", "needs_key": True},
    {"id": "openai", "name": "OpenAI 兼容", "key_url": "https://platform.openai.com/api-keys",
     "default_model": "gpt-4o-mini-tts", "default_url": "https://api.openai.com/v1/audio/speech", "needs_key": True},
    {"id": "fish", "name": "Fish Audio", "key_url": "https://fish.audio/go-api/api-keys/",
     "default_model": "s1", "default_url": "https://api.fish.audio/v1/tts", "needs_key": True},
    {"id": "volc", "name": "火山引擎", "key_url": "https://console.volcengine.com/speech/service/8",
     "default_model": "", "default_url": "https://openspeech.bytedance.com/api/v1/tts", "needs_key": True, "needs_appid": True},
    {"id": "elevenlabs", "name": "ElevenLabs", "key_url": "https://elevenlabs.io/app/settings/api-keys",
     "default_model": "eleven_multilingual_v2", "default_url": "https://api.elevenlabs.io/v1/text-to-speech", "needs_key": True},
    {"id": "edge", "name": "Edge TTS", "key_url": "", "default_model": "", "default_url": "", "needs_key": False},
]

DEFAULTS = {m["id"]: m for m in PROVIDER_META}
SAMPLE_TEXT = "我见过太多聪明人，卡在「再准备准备」这四个字上。今天只做十分钟能做完的那一步。"


class NotConfigured(RuntimeError): pass
class TTSError(RuntimeError): pass


def _read_all():
    try: return json.loads(CONF.read_text(encoding="utf-8")) or {}
    except Exception: return {}


def active_provider() -> str:
    """设置里选的默认配音平台；没选或写了不认识的，都当 MiniMax。"""
    p = str(_read_all().get("tts_provider") or "minimax").strip().lower()
    return p if p in DEFAULTS else "minimax"


def cfg(provider: str = "minimax") -> dict:
    """某个平台的配置块（没填的项补上默认值）。"""
    p = (provider or "minimax").strip().lower()
    if p not in DEFAULTS: p = "minimax"
    c = dict(_read_all().get(p) or {})
    meta = DEFAULTS[p]
    if meta["default_model"]: c.setdefault("model", meta["default_model"])
    if meta["default_url"]: c.setdefault("base_url", meta["default_url"])
    if p == "volc": c.setdefault("cluster", "volcano_tts")
    c.setdefault("voices", [])
    return c


def _write_audio(out_path: str, data: bytes):
    if not data: raise TTSError("配音服务没有返回音频数据")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_bytes(data)


def _synth_minimax(text: str, voice: str, out_path: str, speed: float, c: dict) -> dict:
    if not c.get("key"): raise NotConfigured("MiniMax 还没接入：到「常用设置 → 素材与配音」里填 MiniMax 的 API Key")
    voice = voice or c.get("default_voice")
    if not voice: raise NotConfigured("还没选配音音色：到「常用设置 → 素材与配音」里试听后设一个默认音色")
    if len(text) > 9500: raise TTSError(f"文字太长（{len(text)} 字），MiniMax 一次最多 9500 字")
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
    _write_audio(out_path, bytes.fromhex(hexa))
    return {"audio": out_path, "chars": (j.get("extra_info") or {}).get("usage_characters") or len(text), "provider": "minimax"}


def _synth_openai(text: str, voice: str, out_path: str, speed: float, c: dict) -> dict:
    if not c.get("key"): raise NotConfigured("OpenAI 兼容接口还没填 API Key：到「常用设置 → 素材与配音」里填写")
    voice = voice or c.get("default_voice") or "alloy"
    url = c["base_url"].rstrip("/")
    if not url.endswith("/audio/speech"):
        url = url + "/v1/audio/speech" if not url.endswith("/v1") else url + "/audio/speech"
    body = {"model": c.get("model") or "gpt-4o-mini-tts", "input": text, "voice": voice, "response_format": "mp3", "speed": max(0.25, min(4.0, float(speed)))}
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {c['key']}"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: raw = r.read()
    except urllib.error.HTTPError as e:
        raise TTSError(f"OpenAI 兼容接口报错 {e.code}：{e.read().decode('utf-8', 'ignore')[:220]}")
    except urllib.error.URLError as e:
        raise TTSError(f"连不上 OpenAI 兼容接口：{e.reason}")
    _write_audio(out_path, raw)
    return {"audio": out_path, "chars": len(text), "provider": "openai"}


def _synth_fish(text: str, voice: str, out_path: str, speed: float, c: dict) -> dict:
    if not c.get("key"): raise NotConfigured("Fish Audio 还没填 API Key：到「常用设置 → 素材与配音」里填写")
    voice = voice or c.get("default_voice") or ""
    body = {"text": text, "format": "mp3", "prosody": {"speed": float(speed), "volume": 0}}
    if voice: body["reference_id"] = voice
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {c['key']}"}
    if c.get("model"): headers["model"] = c["model"]
    req = urllib.request.Request(c["base_url"], data=json.dumps(body).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=180) as r: raw = r.read()
    except urllib.error.HTTPError as e:
        raise TTSError(f"Fish Audio 报错 {e.code}：{e.read().decode('utf-8', 'ignore')[:220]}")
    except urllib.error.URLError as e:
        raise TTSError(f"连不上 Fish Audio：{e.reason}")
    _write_audio(out_path, raw)
    return {"audio": out_path, "chars": len(text), "provider": "fish"}


def _synth_volc(text: str, voice: str, out_path: str, speed: float, c: dict) -> dict:
    if not c.get("key") or not c.get("app_id"):
        raise NotConfigured("火山引擎需要同时填写 App ID 和 Access Token（API Key）")
    voice = voice or c.get("default_voice") or "BV001_streaming"
    import uuid
    body = {
        "app": {"appid": str(c["app_id"]), "token": str(c["key"]), "cluster": str(c.get("cluster") or "volcano_tts")},
        "user": {"uid": "onedraft"},
        "audio": {"voice_type": voice, "encoding": "mp3", "speed_ratio": float(speed), "volume_ratio": 1.0, "pitch_ratio": 1.0},
        "request": {"reqid": uuid.uuid4().hex, "text": text, "operation": "query", "with_frontend": 0},
    }
    req = urllib.request.Request(c["base_url"], data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer;{c['key']}"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: j = json.loads(r.read().decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        raise TTSError(f"火山引擎报错 {e.code}：{e.read().decode('utf-8', 'ignore')[:220]}")
    except urllib.error.URLError as e:
        raise TTSError(f"连不上火山引擎：{e.reason}")
    if j.get("code") not in (3000, 0, None):
        raise TTSError(f"火山引擎返回错误 {j.get('code')}：{j.get('message', '')}")
    b64 = j.get("data") or ""
    if not b64: raise TTSError("火山引擎没有返回音频数据")
    _write_audio(out_path, base64.b64decode(b64))
    return {"audio": out_path, "chars": len(text), "provider": "volc"}


def _synth_elevenlabs(text: str, voice: str, out_path: str, speed: float, c: dict) -> dict:
    if not c.get("key"): raise NotConfigured("ElevenLabs 还没填 API Key：到「常用设置 → 素材与配音」里填写")
    voice = voice or c.get("default_voice") or "21m00Tcm4TlvDq8ikWAM"
    url = c["base_url"].rstrip("/") + f"/{voice}"
    body = {"text": text, "model_id": c.get("model") or "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": float(speed)}}
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "xi-api-key": c["key"], "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: raw = r.read()
    except urllib.error.HTTPError as e:
        raise TTSError(f"ElevenLabs 报错 {e.code}：{e.read().decode('utf-8', 'ignore')[:220]}")
    except urllib.error.URLError as e:
        raise TTSError(f"连不上 ElevenLabs：{e.reason}")
    _write_audio(out_path, raw)
    return {"audio": out_path, "chars": len(text), "provider": "elevenlabs"}


def _synth_edge(text: str, voice: str, out_path: str, speed: float, c: dict) -> dict:
    voice = voice or c.get("default_voice") or "zh-CN-XiaoxiaoNeural"
    pct = round((float(speed) - 1.0) * 100)
    rate = f"{pct:+d}%"
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    exe = shutil.which("edge-tts")   # 先用命令行版（装在环境里、或系统 PATH 上都行），没有再试 import
    if exe:
        try:
            r = subprocess.run([exe, "--voice", voice, f"--rate={rate}", "--text", text, "--write-media", out_path], capture_output=True, text=True, timeout=180)
        except subprocess.TimeoutExpired:
            raise TTSError("Edge TTS 超时（180 秒没有返回）")
        if r.returncode != 0 or not Path(out_path).exists():
            raise TTSError(f"Edge TTS 失败：{(r.stderr or r.stdout)[:200]}")
        return {"audio": out_path, "chars": len(text), "provider": "edge"}
    try:
        import asyncio, edge_tts
        async def _run():
            com = edge_tts.Communicate(text, voice, rate=rate)
            await com.save(out_path)
        asyncio.run(_run())
        return {"audio": out_path, "chars": len(text), "provider": "edge"}
    except ImportError:
        raise NotConfigured("本机还没安装 edge-tts，可在终端运行：pip install edge-tts")
    except Exception as e:
        raise TTSError(f"Edge TTS 失败：{e}")


def synthesize(text: str, voice: str, out_path: str, provider: str = None, speed: float = 1.0) -> dict:
    p = (provider or active_provider() or "minimax").strip().lower()
    if p == "auto": p = active_provider()
    text = (text or "").strip()
    if not text: raise TTSError("没有要配音的文字")
    c = cfg(p)
    fn = {
        "minimax": _synth_minimax,
        "openai": _synth_openai,
        "fish": _synth_fish,
        "volc": _synth_volc,
        "elevenlabs": _synth_elevenlabs,
        "edge": _synth_edge,
    }.get(p)
    if not fn: raise NotConfigured(f"未知配音服务：{p}")
    return fn(text, voice or "", out_path, speed, c)


def script_text(lines, pause=0.35, provider: str = None):
    """导演稿 / 口播稿的句子 → 一段配音文字。MiniMax 加 <#0.35#> 停顿标记，其余平台用换行自然停顿。"""
    p = (provider or active_provider() or "minimax").strip().lower()
    ts = [l.get("text", "").strip() for l in lines if l.get("text") and l.get("text").strip() not in ("—", "-")]
    return (f"<#{pause}#>".join(ts)) if p == "minimax" else "\n".join(ts)
