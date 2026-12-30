"""创作者人设：设置页填的称呼和定位，写进所有写稿 / 拆解提示词。

config.json（设置页「常用设置 → 创作者」）：
  user_name   称呼（留空时提示词里叫「作者」）
  persona     账号定位、内容方向、口味（喜欢 / 不喜欢），自由填写，一段话
"""
import od_paths as OP

DEFAULT_PERSONA = "一位短视频创作者。喜欢：具体的痛点、真实场景、清楚的受众、能直接照做的方案；小红书式短句、具体例子、平台原生说法。不喜欢：宽泛抽象、以工具堆砌为中心、浅例子、硬广、像教科书或公众号长文；「众所周知」「在当今时代」「赋能」这类空话。"


def name():
    n = (OP.cfg().get("user_name") or "").strip()
    return n or "作者"


def handle():
    return (OP.cfg().get("brand_handle") or "").strip()


def persona():
    return (OP.cfg().get("persona") or "").strip() or DEFAULT_PERSONA


def fill(text):
    """把提示词里的 {{user}} / {{persona}} 换成设置里的称呼和人设。"""
    return text.replace("{{user}}", name()).replace("{{persona}}", persona())
