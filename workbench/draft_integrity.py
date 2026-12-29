"""Keep authored content independent from derived visual and publishing files."""
import difflib
import os
import re
import tempfile
from pathlib import Path


def atomic_text(path, text):
    target = Path(path)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            tmp.replace(target)
        finally:
            tmp.unlink(missing_ok=True)


def normalize(text):
    # Preserve signs, decimal separators and punctuation inside numbers.
    text = re.sub(r"(?<=\d)[.,，](?=\d)", lambda m: "．" if m[0]=="." else "﹐", text)
    return re.sub(r"[\s，。、！？!?,.：:；;“”\"‘’（）()…]", "", text)


def mismatch(original, voice):
    lines = voice.get("lines") or []
    body = "".join(row["text"] for row in lines
                   if not (row.get("role") == "outro" and row["text"].strip() in ("", "—")))
    want, got = normalize(original), normalize(body)
    if want == got and want:
        return ""
    delta = next((op for op in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes()
                  if op[0] != "equal"), ("", 0, 0, 0, 0))
    _, a, b, c, d = delta
    return (f"原稿第 {a+1} 字附近不一致，原文「{want[a:min(b,a+20)] or '空'}」，"
            f"断句稿「{got[c:min(d,c+20)] or '空'}」。请在草稿里核对并确认口播稿，再继续。")


def lines(doc):
    return [(row.get("id"), row.get("text")) for row in (doc or {}).get("lines", [])]


def stale(script, voice):
    return bool(script and voice and (not voice.get("confirmed_at") or lines(script) != lines(voice)
                or any(voice.get(key) and voice[key] != script.get(key) for key in ("record_mode","chapters"))))


def authored(script, voice):
    fields = ("topic","title_options","opening","cover","chapters","lines","platform","aspect")
    return {**(script or {}), **{k: voice[k] for k in fields if voice and k in voice}}


def latest_publish(folder, projects):
    paths = [folder / "发布文案.md", *(p["publish_md"] for p in projects
             if not p.get("test") and p.get("publish_md"))]
    return max((p for p in paths if p.is_file()), default=None, key=lambda p:p.stat().st_mtime_ns)
