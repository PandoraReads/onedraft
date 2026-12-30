"""Search real catalog data using descriptions and layout IDs."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))

QUERIES = (
    ("中英一起亮，最后遮住中文让观众回想", "phrase-gloss"),
    ("英文原句逐段出现，重点词组高亮，中英对照，最后隐藏翻译", "phrase-gloss"),
    ("把英语长句按意群拆开，一段段出现", "sentence-segments"),
    ("词根和词缀拼在一起组成生词", "word-assembly"),
    ("引用一段原文并标出出处", "source-extract"),
    ("错句逐字修正回放", "inline-revision"),
    ("卡片翻转后揭晓数字", "split-flap"),
    ("开场揭晓一个大数字", "hero-stat"),
    ("用折线图显示每个月增长", "data-story"),
    ("用条形图比较几个类别的数量", "data-bar"),
    ("圆环显示多个完成进度", "effects-donut-progress"),
    ("两组数据的流向搭成桑基图", "effects-sankey-flow"),
    ("甘特图看任务是否并行", "critical-path"),
    ("放一条时间轴说明前后发生的事", "timeline"),
    ("左右两个画面对照改版之前和之后", "ab-split"),
    ("用天平权衡两个选择", "balance-scale"),
    ("用散点图解释两个特征的关系", "scatter-relation"),
    ("手机屏幕里显示弹出来的通知", "bo-phone"),
    ("模拟命令行逐字输入", "terminal"),
    ("几个聊天气泡按顺序出现", "chat-thread"),
    ("把几个步骤画成流程图", "workflow-flow"),
    ("界面 A 切换成界面 B，元素一起变形", "ui-morph"),
    ("地铁线路沿站点生长", "transit-map"),
    ("镜头在前景和背景之间转移焦点", "focus-shift"),
    ("章节转场用相机光圈收拢", "iris-mode"),
    ("切到下一章就让色块扫过全屏", "color-wipe"),
    ("书签翻一页进入下一章", "bookmark-turn"),
    ("用胶带贴一行大标题", "tape-title"),
    ("用马赛克像素小人闯关", "pixel-quest"),
)


class LayoutSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from server import library

        cls.catalog = library(layouts_only=True)

    def search(self, words, **options):
        from layout_search import search

        return search(self.catalog, words, **options)

    def test_descriptions(self):
        names = {row["name"] for row in self.catalog["layouts"]}
        evaluated = [(q, expected) for q, expected in QUERIES if expected in names]
        self.assertGreaterEqual(len(evaluated), 23)
        misses = []
        for query, expected in evaluated:
            found = self.search(query)["items"][:3]
            if expected not in {row["name"] for row in found}:
                misses.append((query, expected, found))
            self.assertTrue(all(row["reasons"] for row in found))
        self.assertGreaterEqual((len(evaluated) - len(misses)) / len(evaluated), 0.8, misses)
        print(f"{len(evaluated) - len(misses)}/{len(evaluated)} catalog search fixtures in top 3", misses)

    def test_no_match_and_exact(self):
        for query in ("织梦水母漫游土星", "显示一下", "qzxv", "火山喷发岩浆淹没树林"):
            self.assertFalse(self.search(query)["items"])
        self.assertEqual(self.search("HERO STAT")["items"][0]["name"], "hero-stat")
        self.assertEqual(self.search("大数字")["items"][0]["name"], "hero-stat")
        with self.assertRaises(ValueError):
            self.search("a" * 161)

    def test_scene_beats_generic_action_overlap(self):
        hits = self.search("英文原句逐段出现，中英对照，最后隐藏翻译")["items"]
        self.assertEqual(hits[0]["name"], "phrase-gloss")
        self.assertNotIn("evidence-timeline", {hit["name"] for hit in hits})
        self.assertTrue(self.search("透明背景")["items"])
        fallback = next(hit for hit in hits if hit["name"] == "sentence-segments")
        self.assertIn("隐藏内容", fallback["unverified"])

    def test_hard_filters_and_discontinued_layouts(self):
        results = self.search("前后对比", intent="compare", capability="reveal")["items"]
        self.assertTrue(results)
        catalog = {entry["name"]: entry for entry in self.catalog["layouts"]}
        self.assertTrue(all("reveal" in catalog[r["name"]]["capabilities"]["events"] for r in results))
        self.assertFalse(self.search("screen-annotate")["items"])
        for query, removed in (("漏斗筛选", "funnel"), ("色条数据", "data-stripes"), ("贴纸换主", "sticker-swap")):
            self.assertNotIn(removed, {row["name"] for row in self.search(query)["items"]})
        self.assertFalse(self.search("大数字", intent="time")["items"])
        with self.assertRaises(ValueError):
            self.search("大数字", capability="bad")


if __name__ == "__main__":
    unittest.main()
