"""剪映音乐库 / 音效库：按 ID 从本机缓存引用（测试 13 已验证）。
lookup("鼠标单击") 或 lookup("6896679376260189453") -> (id, 名称, 缓存文件)"""
import json, os
import pyJianYingDraft as d
from paths import MUSIC, ROOT
_cfg = None; _names = None
def _load():
    global _cfg, _names
    if _cfg is None:
        _cfg = {x["resourceId"]: x["path"] for x in json.load(open(MUSIC + "/downLoadcfg"))["list"] if x["resourceId"]}
        cat = json.load(open(ROOT + "/motion/catalog/jianying_audio_used.json", encoding="utf-8"))
        _names = {x["name"]: x for x in cat}
        _names.update({x["id"]: x for x in cat})
def lookup(key: str):
    _load()
    it = _names.get(key)
    rid = it["id"] if it else key
    if rid not in _cfg:
        raise KeyError(f"剪映缓存里没有「{key}」：请在剪映里用一次或点一下下载，再重新编译")
    return rid, (it["name"] if it else rid), MUSIC + "/" + _cfg[rid]
def material(key: str, kind: str):
    """kind: music | sound"""
    rid, name, path = lookup(key)
    m = d.AudioMaterial(path, material_name=name)
    m._lib = (rid, kind)
    return m
_orig = d.AudioMaterial.export_json
def _export(self):
    j = _orig(self)
    if hasattr(self, "_lib"):
        rid, kind = self._lib
        j.update(music_id=rid, effect_id=rid if kind == "sound" else "", type=kind,
                 category_name="音效" if kind == "sound" else "音乐", source_platform=1, check_flag=1)
    return j
d.AudioMaterial.export_json = _export
