"""画面处理：滤镜 + 美颜 / 美体 / 美妆 / 肤色。全部写成剪映原生效果，在剪映里还能继续调。
look 格式（timeline.json 里任何视频片段都可以带）：
  {"filter": "奶油肤", "filter_intensity": 60,
   "beauty": {"skin.smooth": 40, "skin.whitening": 20, "shape.slim": 15},   # 剪映滑杆原值 0~100
   "makeup": "原生", "makeup_intensity": 60,
   "skin_tone": "暖白", "skin_tone_intensity": 50, "cold_warm": 50}
也可以写 {"preset": "口播暖肤"}，预设在 engine/presets/looks.json。"""
import json, os, uuid
import pyJianYingDraft as d
from beauty_meta import BEAUTY_CATALOG, SKIN_TONE_PRESETS, MAKEUP_ROOT, build_figure_algorithm_path
from figure import FigureEffect

_PENDING = {}          # segment_id -> [figure json]
_PLACEHOLDER = str(uuid.uuid4()).upper()
_PRESETS = os.path.join(os.path.dirname(__file__), "presets", "looks.json")

def resolve_look(look):
    if not look: return {}
    if "preset" in look:
        base = json.load(open(_PRESETS, encoding="utf-8"))[look["preset"]]
        return {**base, **{k: v for k, v in look.items() if k != "preset"}}
    return look

def apply(seg: d.VideoSegment, look):
    look = resolve_look(look)
    if not look: return []
    done = []
    if look.get("filter"):
        seg.add_filter(d.FilterType[look["filter"]], look.get("filter_intensity", 100))
        done.append(f"滤镜 {look['filter']} {look.get('filter_intensity', 100)}")
    if look.get("adjust"):
        done += adjust(seg, look["adjust"], look.get("_adjust_with_resource", False))
    algo = build_figure_algorithm_path(_PLACEHOLDER, seg.material_id)
    figs = []
    for key, val in (look.get("beauty") or {}).items():
        g, n = key.split(".")
        figs.append(FigureEffect(BEAUTY_CATALOG[g][n], val, algorithm_artifact_path=algo))
        done.append(f"{BEAUTY_CATALOG[g][n].draft_name} {val}")
    if look.get("makeup"):
        figs.append(FigureEffect(BEAUTY_CATALOG["makeup"][look["makeup"]], look.get("makeup_intensity", 60), algorithm_artifact_path=algo))
        done.append(f"美妆 {look['makeup']} {look.get('makeup_intensity', 60)}")
    if look.get("skin_tone"):
        figs.append(FigureEffect(SKIN_TONE_PRESETS[look["skin_tone"]], look.get("skin_tone_intensity", 50),
                                 cold_warm=look.get("cold_warm", 0), algorithm_artifact_path=algo))
        done.append(f"肤色 {look['skin_tone']}")
    if figs:
        figs.append(FigureEffect(MAKEUP_ROOT, 0.0, algorithm_artifact_path=algo))
        _PENDING.setdefault(seg.segment_id, []).extend(f.export_json() for f in figs)
    return done

# 调节面板（用剪映"保存预设"取到参数名与换算：双向滑杆 ±50 → ±1，单向 0~100 → 0~1）
ADJ_BIPOLAR = {"temperature": "色温", "tone": "色调", "saturation": "饱和度", "brightness": "亮度", "contrast": "对比度",
               "highlight": "高光", "shadow": "阴影", "light_sensation": "光感", "vignetting": "暗角",
               "white": "白色", "black": "黑色", "natural_saturation": "自然饱和度"}
ADJ_UNIPOLAR = {"sharpen": "锐化", "fade": "褪色", "particle": "颗粒", "clear": "清晰"}
ADJ_RESOURCE = ("7416258989467374091", "")   # 剪映"调色所有小项"；验证中

def adjust(seg, params, with_resource=False):
    out = []
    for k, v in params.items():
        if k in ADJ_BIPOLAR: val = v / 50.0
        elif k in ADJ_UNIPOLAR: val = v / 100.0
        else: raise KeyError(f"未知调节项：{k}")
        j = {"adjust_params": [], "apply_target_type": 0, "category_id": "", "category_name": "", "effect_id": "",
             "id": uuid.uuid4().hex, "name": "", "path": "", "platform": "all", "request_id": "",
             "resource_id": ADJ_RESOURCE[0] if with_resource else "", "source_platform": 0, "type": k,
             "value": round(val, 6), "version": ""}
        _PENDING.setdefault(seg.segment_id, []).append(j)
        out.append(f"{ADJ_BIPOLAR.get(k) or ADJ_UNIPOLAR.get(k)} {v}")
    return out

def patch_draft(draft_content_path):
    """保存后补丁：把美颜素材写进 materials.effects，并挂到对应片段的 extra_material_refs。"""
    if not _PENDING: return 0
    j = json.load(open(draft_content_path, encoding="utf-8"))
    eff = j["materials"].setdefault("effects", []); n = 0
    for tr in j["tracks"]:
        for sg in tr["segments"]:
            for f in _PENDING.get(sg["id"], []):
                eff.append(f); sg["extra_material_refs"].append(f["id"]); n += 1
    json.dump(j, open(draft_content_path, "w", encoding="utf-8"), ensure_ascii=False)
    _PENDING.clear()
    return n
