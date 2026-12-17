"""OneDraft 路径配置（剪辑引擎用）。

两种运行方式：
  1. 本机（源码运行或打包成 .app）：数据目录和程序目录由 workbench/od_paths.py 解析；
     剪映草稿目录、音乐缓存取设置页 / config.json，没有就用默认位置。
  2. Linux 虚拟机（~/mnt/ 挂载 Mac 目录）：写进草稿的路径要换回 Mac 真实路径（to_mac）。
"""
import json, os, sys
from pathlib import Path

HOME = os.path.expanduser("~")
ROOT = str(Path(__file__).resolve().parents[1])   # 程序根目录（只读资源）
_WB = os.path.join(ROOT, "workbench")
if _WB not in sys.path: sys.path.insert(0, _WB)
import od_paths as OP

VM = ROOT.startswith(HOME + "/mnt/")
CFG_FILE = os.path.join(ROOT, "workbench", "config.json")
CFG = OP.cfg()
resolve = OP.resolve   # timeline.json / meta.json 里的路径：绝对路径原样；相对路径按数据目录 / 程序目录解析

MAC_HOME = os.environ.get("OC_MAC_HOME") or HOME   # 在虚拟机里跑时，Mac 上对应的家目录
if VM:
    MAP = [  # (VM 挂载路径, Mac 路径)；Mac 那边的草稿目录可以按「设置页 / OC_MAC_DRAFTS」指定
        (HOME + "/mnt/onedraft", os.environ.get("OC_MAC_ROOT") or MAC_HOME + "/onedraft"),
        (HOME + "/mnt/剪映草稿", os.environ.get("OC_MAC_DRAFTS") or MAC_HOME + "/Movies/JianyingPro/User Data/Projects/com.lveditor.draft"),
        (HOME + "/mnt/music", MAC_HOME + "/Movies/JianyingPro/User Data/Cache/music"),
        (HOME + "/mnt/effect", MAC_HOME + "/Movies/JianyingPro/User Data/Cache/effect"),
    ]
    DRAFTS = HOME + "/mnt/剪映草稿/JianyingPro Drafts"
    MUSIC = HOME + "/mnt/music"
else:
    MAP = []
    DRAFTS = OP.jianying_drafts_dir()
    MUSIC = os.environ.get("OC_MUSIC") or CFG.get("music_cache") or HOME + "/Movies/JianyingPro/User Data/Cache/music"
RESSDK = os.environ.get("OC_RESSDK") or CFG.get("ressdk_dir") or HOME + "/Movies/JianyingPro/User Data/Cache/ressdk_db"
MODELS = str(OP.MODELS_DIR)
WORK = str(OP.WORK)   # 数据目录下的 _work（缓存、中间产物都放这里；应用版的程序目录带签名、不能写）


def to_mac(s: str) -> str:
    for vm, mac in MAP:
        s = s.replace(vm, mac)
    return s
