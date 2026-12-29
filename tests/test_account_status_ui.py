"""Run the review UI against isolated account and job responses."""
import os
import sys
import shutil
import subprocess
import time
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'workbench'), str(ROOT / 'motion/tools')]


def exercise(page, url):
    errors = []
    page.set_default_timeout(6500)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('https://**/*', lambda r: r.abort())
    page.route('**/api/update/check*', lambda r: r.fulfill(json={}))
    page.route('**/api/projects', lambda r: r.fulfill(json=[]))
    page.add_init_script("""localStorage.setItem('od-tab', 'review');
        localStorage.setItem('od-rv-view','account')""")
    waiting = {'key':'bili', 'name':'B站', 'bound':False, 'status':'', 'busy':'等你扫码登录'}
    reading = {**waiting, 'bound':True, 'busy':'读取中', 'status':'ok'}
    finished = {**reading, 'busy':'', 'nick':'测试用户', 'fans':42}
    active = {'id':'first', 'kind':'acc-bind', 'target':'acc:bili', 'status':'running',
              'name':'acc-bind', 'progress':'等待扫码'}
    platform = waiting
    jobs = [active]
    page.route('**/api/accounts/status', lambda r: r.fulfill(json={'browser':True, 'platforms':[platform]}))
    page.route('**/api/review/accounts', lambda r: r.fulfill(json={
        'mock': not platform['bound'], 'manual':[],
        'accounts': [] if platform['bound'] else [{'name':'虚构账号', 'platform':'B站',
            'income':[], 'followers':[{'date':'2026-12-01', 'n':999}]}]}))
    page.route('**/api/jobs*', lambda r: r.fulfill(json={'jobs':jobs}))
    page.goto(url)
    page.wait_for_selector('.rv-bind')
    assert '示例数据' not in page.inner_text('#rvPane')
    assert '虚构账号' not in page.inner_text('#rvPane')
    assert '扫码' in page.inner_text('.rv-bst')
    page.evaluate('jobDock()')
    assert 'B站' in page.inner_text('#jobDock')
    page.get_by_role('button', name='关闭任务提示').click()
    page.evaluate('jobDock()')
    assert page.locator('#jobDock').count() == 0
    assert '扫码' in page.inner_text('.rv-bst')
    platform = reading
    page.evaluate("window.dispatchEvent(new Event('focus'))")
    page.wait_for_selector('.rv-bst:has-text("读取中")')
    assert '等你扫码' not in page.inner_text('.rv-bind')
    jobs = [{**active, 'id':'second', 'kind':'acc-fetch', 'name':'acc-fetch'}]
    page.evaluate('jobDock()')
    page.wait_for_selector('#jobDock')
    page.route('**/api/jobs', lambda r: r.fulfill(status=503, json={'error':'临时不可用'}), times=1)
    page.evaluate('jobDock()')
    jobs = []
    platform = finished
    page.wait_for_selector('.rv-bst:text-is("已绑定")')
    assert '测试用户' in page.inner_text('.rv-bind')
    page.wait_for_selector('#jobDock', state='detached')
    assert page.is_visible('[data-acc="fetch"]')
    page.click('.rv-seg [data-v="create"]')
    page.evaluate("window.dispatchEvent(new Event('focus'))")
    page.wait_for_selector('.rv-kpi')
    assert not page.locator('.rv-bind').count()
    assert not errors, errors


def check_wx_refresh(browser, url, server):
    """Exercise the actual bind endpoint and keep an observer tab open across the final save."""
    signed_in = threading.Event()
    fetched = threading.Event()
    parsing = threading.Event()
    finish = threading.Event()
    acc = server.ACC
    for path in (acc.DATA, acc.RAW, acc.PROF):
        if not path.resolve().is_relative_to(ROOT):
            raise RuntimeError("Account test paths must be in the disposable checkout")
    reread = threading.Event()

    def run(args, timeout):
        assert args[1] == 'wx'
        assert (signed_in if args[0] == 'login' else fetched).wait(20)
        return {'ok': True}

    def parse(plat, raw):
        parsing.set()
        assert finish.wait(20)
        return {'name': '视频号测试', 'fans': 456 if reread.is_set() else 123}

    def open_review():
        page = browser.new_page()
        page.set_default_timeout(7500)
        page.route('https://**/*', lambda r: r.abort())
        page.route('**/api/update/check*', lambda r: r.fulfill(json={}))
        page.route('**/api/projects', lambda r: r.fulfill(json=[]))
        page.add_init_script("""localStorage.setItem('od-tab','review');
            localStorage.setItem('od-rv-view','account')""")
        page.goto(url)
        page.wait_for_selector('.rv-bind')
        return page

    def wx(page):
        return page.locator('.rv-bind').filter(has_text='视频号')

    with patch.object(acc, 'browser_ready', return_value=True), \
            patch.object(acc, '_run', side_effect=run), patch.object(acc, 'parse_raw', side_effect=parse):
        server.JOBS.start()
        page = open_review()
        try:
            wx(page).locator('[data-acc="bind"]').click()
            wx(page).locator('.rv-bst:has-text("扫码")').wait_for()
            signed_in.set()
            wx(page).locator('.rv-bst:has-text("读取中")').wait_for()
            observer = open_review()
            wx(observer).locator('.rv-bst:has-text("读取中")').wait_for()
            fetched.set()
            assert parsing.wait(5)
            # The observer never submitted the job, so it cannot rely on a local completion callback.
            with observer.expect_response('**/api/review/accounts') as response:
                pass
            assert response.value.ok
            assert "读取中" in wx(observer).inner_text()
            finish.set()
            for tab in (page, observer):
                tab.locator('.rv-accn:has-text("123")').wait_for()
                assert '视频号测试' in wx(tab).inner_text()
                assert wx(tab).locator('[data-acc="fetch"]').is_visible()
                assert not tab.locator('.rv-bst:has-text("读取中")').count()
            reread.set()
            fetched.clear()
            wx(page).locator('[data-acc="fetch"]').click()
            wx(page).locator('.rv-bst:has-text("读取中")').wait_for()
            fetched.set()
            page.locator('.rv-accn:has-text("456")').wait_for()
            assert '456' in wx(page).inner_text()
            assert page.locator('.rv-accn').count() == 1
        finally:
            signed_in.set()
            fetched.set()
            finish.set()
            deadline = time.monotonic() + 5
            while server.JOBS.active() and time.monotonic() < deadline:
                time.sleep(.025)
            assert not server.JOBS.active()


def run_isolated():
    if ROOT != Path(os.environ["OD_TEST_CHECKOUT"]).resolve():
        raise RuntimeError("Expected a temporary copy of the workbench")
    from capture import find_chrome
    import server
    with ThreadingHTTPServer(('127.0.0.1', 0), server.H) as httpd, sync_playwright() as pw:
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        browser = pw.chromium.launch(executable_path=find_chrome())
        try:
            url = f'http://127.0.0.1:{httpd.server_port}'
            exercise(browser.new_page(), url)
            check_wx_refresh(browser, url, server)
        finally:
            browser.close()
            httpd.shutdown()
            thread.join()


def test_account_ui():
    """Even on a failed assertion, daemon jobs can only write to this private copy."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        for sub in ('workbench/web', 'engine', 'motion/tools', 'motion/catalog', 'motion/styles', 'motion/templates'):
            shutil.copytree(ROOT/sub, root/sub, ignore=shutil.ignore_patterns('__pycache__', '.env*', '*.bak*'))
        for source in (ROOT/'workbench').glob('*.py'):
            shutil.copy2(source, root/'workbench'/source.name)
        (root/'tests').mkdir()
        test = root/'tests'/Path(__file__).name
        shutil.copy2(__file__, test)
        env = dict(os.environ, OD_TEST_CHECKOUT=str(root), HOME=str(root), USERPROFILE=str(root),
                   ONEDRAFT_HOME=str(root/'home'), ONEDRAFT_DATA_DIR=str(root/'data'),
                   OC_DRAFTS=str(root/'drafts'), OC_NO_BROWSER='1')
        subprocess.run([sys.executable, '-I', str(test), '--isolated'], cwd=root, env=env,
                       timeout=100, check=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--isolated']:
        run_isolated()
    else:
        test_account_ui()
