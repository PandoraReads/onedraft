"""生成版式 template.html 的小工具（只在开发时用）：skeleton + 变量声明 + CSS + JS。"""
import json, os
SK = open(os.path.join(os.path.dirname(__file__), "_layout_skeleton.html"), encoding="utf-8").read()
ROOT = os.path.join(os.path.dirname(__file__), "..", "templates")
def V(i, label, default):
    return {"id": i, "type": "string", "label": label, "default": default if isinstance(default, str) else json.dumps(default, ensure_ascii=False)}
BG = V("bg", "背景：paper / green / white", "paper")
def make(name, decl, css, js, example):
    d = os.path.join(ROOT, name); os.makedirs(d + "/examples", exist_ok=True)
    decl_s = json.dumps(decl, ensure_ascii=False).replace("'", "&#39;")
    open(d + "/template.html", "w", encoding="utf-8").write(SK.replace("__DECL__", decl_s).replace("__CSS__", css).replace("__JS__", js))
    for k, v in example.items():
        open(f"{d}/examples/{k}.json", "w", encoding="utf-8").write(json.dumps(v, ensure_ascii=False))
