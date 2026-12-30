"""Confirmed adoption journal and offline source archive HTTP contract."""
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen
from unittest.mock import patch
from zipfile import ZipFile
import json
import os
import runpy
import sys
import unittest

from test_motion_trial import MotionTrial, ROOT

EXPORT = "/api/motion-export"
HISTORY = "/api/motion-adoptions"


class Release(MotionTrial):
    def adoption_list(self):
        return self.call(HISTORY + "?" + urlencode({"project": self.pid}))["items"]

    def adopt(self, trial):
        return self.call("/api/motion-apply", {"receipt": trial["receipt"], "confirm": True})

    def download(self, href):
        with urlopen(self.origin + href, timeout=30) as response:
            self.assertEqual(response.headers.get_content_type(), "application/zip")
            return ZipFile(BytesIO(response.read()))

    def test_records_only_successful_confirmation_once(self):
        before = self.path.read_bytes()
        trial = self.trial()
        self.call("/api/motion-review?" + urlencode({"receipt": trial["receipt"]}))
        self.assertEqual(self.adoption_list(), [])
        with self.download(trial["source"]["url"]) as archive:
            self.assertIn("template.html", archive.namelist())
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.adoption_list(), [])
        result = self.adopt(trial)
        item, = self.adoption_list()
        self.assertEqual(item["id"], result["adoption"]["id"])
        self.assertEqual(item["version"], trial["version"])
        self.assertEqual(item["line"], "L2")
        self.assertEqual(item["layout"], "phrase-gloss")
        self.assertNotIn(trial["text"], str(item))
        with self.assertRaises(HTTPError):
            self.adopt(trial)
        second = self.trial()
        self.adopt(second)
        self.assertEqual([r["id"] for r in self.adoption_list()], [item["id"]])
        with patch.object(self.server, "MOTION_TRIALS", self.server.motion_trial.Trials()):
            self.assertEqual([r["id"] for r in self.adoption_list()], [item["id"]])
        self.assertIsNotNone(item["source"]["url"])

    def test_failed_write_does_not_count(self):
        trial = self.trial()
        with patch.object(self.server.P.TE, "store_script", side_effect=OSError("failed before write")):
            with self.assertRaises(HTTPError):
                self.adopt(trial)
        self.assertEqual(self.adoption_list(), [])
        self.assertTrue(self.adopt(trial)["ok"])
        self.assertEqual(len(self.adoption_list()), 1)

    def test_interrupted_journal_commit_recovers_confirmed_application(self):
        trial = self.trial()
        rename = os.replace

        def interrupted(before, after):
            if Path(before).name.startswith("pending-"):
                raise OSError("interrupted after script write")
            return rename(before, after)

        with patch.object(self.server.motion_adoptions.os, "replace", side_effect=interrupted):
            with self.assertRaises(HTTPError):
                self.adopt(trial)
        self.assertIn("phrase-gloss", self.path.read_text())
        with patch.object(self.server, "MOTION_TRIALS", self.server.motion_trial.Trials()):
            item, = self.adoption_list()
            self.assertEqual(item["version"], trial["version"])
        self.assertFalse(list((self.project / "motion_adoptions").glob("pending-*")))

    def test_confirm_page_and_cli_export(self):
        from capture import find_chrome
        from playwright.sync_api import sync_playwright

        trial = self.trial()

        def cli(*args):
            stdout, stderr, code = StringIO(), StringIO(), 0
            entry = str(ROOT / "onedraft.py")
            argv = [entry, *args, "--port", self.origin.rsplit(":", 1)[1]]
            with patch.object(sys,"argv",argv), redirect_stdout(stdout), redirect_stderr(stderr):
                try:
                    runpy.run_path(entry,run_name="__main__")
                except SystemExit as error:
                    code = error.code
            return SimpleNamespace(returncode=code,stdout=stdout.getvalue(),stderr=stderr.getvalue())

        target = self.project.parent / "source.zip"
        command = ["motion-export",trial["layout"],str(target),"--version",trial["source"]["version"]]
        exported = cli(*command)
        self.assertEqual(exported.returncode,0,exported.stderr)
        self.assertEqual(json.loads(exported.stdout)["bytes"],target.stat().st_size)
        self.assertNotEqual(cli(*command).returncode,0)
        bad_version = cli("motion-export",trial["layout"],str(target),"--version","0"*64)
        self.assertIn("源码版本已变更",bad_version.stderr)
        inspected = json.loads(cli("motion-inspect",trial["layout"]).stdout)
        self.assertEqual(inspected["source"]["version"],trial["source"]["version"])
        self.assertEqual(self.adoption_list(),[])
        with sync_playwright() as pw, pw.chromium.launch(executable_path=find_chrome()) as browser:
            page = browser.new_page(accept_downloads=True)
            page.goto(self.origin + trial["review"])
            page.wait_for_selector("#apply:enabled")
            self.assertTrue(page.get_by_role("link",name="导出源码").is_visible())
            history = browser.new_page()
            history.goto(self.origin + page.get_by_role("link",name="采用记录").get_attribute("href"))
            history.get_by_text("当前筛选没有采用记录。").wait_for()
            with page.expect_download() as download:
                page.get_by_role("link",name="导出源码").click()
            self.assertTrue(download.value.suggested_filename.endswith(".zip"))
            self.assertEqual(self.adoption_list(),[])
            page.get_by_role("button",name="确认应用到这一句").click()
            page.get_by_text("已保存采用记录",exact=False).wait_for()
            history.reload()
            history.get_by_role("heading",name=trial["label"]).wait_for()
            self.assertEqual(history.locator("#records li").count(),1)
            self.assertEqual(history.locator("#projects").input_value(),self.pid)
        result = cli("motion-adoptions","--project",self.pid,"--layout",trial["layout"])
        self.assertEqual(result.returncode,0,result.stderr)
        item, = json.loads(result.stdout)["items"]
        self.assertEqual(item["version"],trial["version"])

    def test_export_offline_with_attribution_and_without_project_data(self):
        trial = self.trial()
        href = trial["source"]["url"]
        with self.download(href) as archive:
            names = set(archive.namelist())
            self.assertTrue({"index.html", "template.html", "style.css", "vars.js", "gsap.min.js",
                             "fonts/LXGW-OFL.txt", "examples/demo.json", "manifest.json", "README.md"} <= names)
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(manifest["version"], trial["source"]["version"])
            self.assertEqual(manifest["layout"], "phrase-gloss")
            self.assertNotIn(self.pid, archive.read("manifest.json").decode())
            self.assertNotIn("现在想一想", archive.read("vars.js").decode())
            self.assertNotIn("在原句里认识 ran into", archive.read("vars.js").decode())
            self.assertNotIn("/layout-assets/", archive.read("index.html").decode())
            self.assertTrue(all(not name.startswith("/") and ".." not in Path(name).parts for name in names))
            with TemporaryDirectory() as directory:
                archive.extractall(directory)
                from capture import find_chrome
                from playwright.sync_api import sync_playwright

                with sync_playwright() as pw:
                    with pw.chromium.launch(executable_path=find_chrome()) as browser:
                        page = browser.new_page(offline=True)
                        page.goto((Path(directory)/"index.html").as_uri())
                        timeout = monotonic() + 5
                        while monotonic() < timeout:
                            if page.evaluate("window.__timelines?.root?.time() > 0"):
                                break
                            page.wait_for_timeout(50)
                        self.assertGreater(page.evaluate("window.__timelines?.root?.time() || 0"),0)
                        self.assertTrue(page.locator(".original").count())
        with self.assertRaises(HTTPError) as error:
            self.download(EXPORT + "?" + urlencode({"layout":"phrase-gloss","version":"0"*64}))
        self.assertEqual(error.exception.code,409)

    def test_export_dependent_layout_and_reject_upload(self):
        with self.download(EXPORT + "?" + urlencode({"layout":"transfer-board","aspect":"9x16"})) as archive:
            names = set(archive.namelist())
            self.assertIn("source/shared/lesson.html", names)
            self.assertIn("source/shared/page-window.js", names)
            self.assertNotIn("<!--OD_BOARD-->",archive.read("index.html").decode())
        upload = self.project/"uploaded"
        upload.mkdir()
        (upload/"template.html").write_text("<p>private</p>")
        (upload/"meta.json").write_text('{"uploaded_at":"2026-12-31"}')
        with patch.object(self.server,"preview_template",return_value=upload), self.assertRaises(HTTPError):
            self.download(EXPORT+"?layout=phrase-gloss")


# The integration suite augments its fixture without duplicating original tests.
for attr in MotionTrial.__dict__:
    if attr.startswith("test_"):
        setattr(Release,attr,None)
del MotionTrial

if __name__ == "__main__":
    unittest.main()
