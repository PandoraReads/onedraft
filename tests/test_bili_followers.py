"""Offline fixtures for the Bilibili creator overview and per-video statistics."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
import accounts

HOME = "https://member.bilibili.com/x/web/index/v2/home"
ARCHIVE = "https://member.bilibili.com/x/web/data/archive/index"


def overview(total):
    metrics = [
        {"key": "coin", "name": "投币", "total": 9876},
        {"key": "fans", "name": "粉丝数", "total": total, "incr": 4},
    ]
    return {"code": 0, "data": {"modules": [
        {"type": 2, "data": None},
        {"type": 1, "code": 0, "data": {"video": {"metrics": metrics}}},
    ]}}


def parse(*responses, plat="bili"):
    with tempfile.TemporaryDirectory() as folder:
        for i, (url, body) in enumerate(responses):
            (Path(folder) / f"{i:03d}.json").write_text(
                json.dumps({"url": url, "body": body}), encoding="utf-8")
        return accounts.parse_raw(plat, folder)


class BiliFollowers(unittest.TestCase):
    def test_only_creator_overview_is_authoritative(self):
        archive = (ARCHIVE, {"code": 0, "data": {"list": [
            {"real_stat": {"fans": 9}, "stat": {"fans": 70}} for _ in range(12)
        ]}})
        other = (HOME + "/other", {"data": {"fans_count": 90000, "name": "其他账号"}})
        creator = (HOME + "?source=creator", overview(2457))
        for responses in ((archive, creator, other), (other, creator, archive)):
            parsed = parse(*responses)
            self.assertEqual(parsed["fans"], 2457)
            self.assertIsNone(parsed["name"])

    def test_exclude_other_modules_in_same_home_response(self):
        overview_module = overview(3210)["data"]["modules"][1]
        other = {**overview(11)["data"]["modules"][1], "type": 4, "title": "粉丝排行"}
        for modules, expected in (([other], None), ([other, overview_module], 3210)):
            with self.subTest(expected=expected):
                body = {"code": 0, "data": {"modules": modules}}
                self.assertEqual(parse((HOME, body))["fans"], expected)

    def test_no_fallback_to_video_or_other_accounts(self):
        for url in (ARCHIVE, HOME + "/extra", "https://example.invalid/" + HOME):
            with self.subTest(url=url):
                body = {**overview(4567), "fans": 9}
                self.assertIsNone(parse((url, body))["fans"])

    def test_ignore_missing_invalid_or_failed_totals(self):
        for val in (None, False, -42, 2.5, "3千", ""):
            with self.subTest(val=val):
                self.assertIsNone(parse((HOME, overview(val)))["fans"])
        for body in ({"code": 0, "data": None}, {**overview(45), "code": -101},
                     {"code": 0, "data": {"modules": [{"type": 1, "code": -1, "data": overview(48)["data"]["modules"][1]["data"]}]}}):
            self.assertIsNone(parse((HOME, body))["fans"])

    def test_zero_string_and_later_response(self):
        self.assertEqual(parse((HOME, overview("1024")))["fans"], 1024)
        self.assertEqual(parse((HOME, overview(12)), (HOME, overview(0)))["fans"], 0)
        self.assertEqual(parse((HOME, overview(7)), (HOME, overview(None)))["fans"], 7)

    def test_other_platforms_keep_their_existing_parser(self):
        row = {"data": {"fans_count": 56, "nickname": "示例"}}
        parsed = parse(("https://example.invalid", row), plat="wx")
        self.assertEqual((parsed["fans"], parsed["name"]), (56, "示例"))


if __name__ == "__main__":
    unittest.main()
