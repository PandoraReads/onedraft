"""Run with the local Chromium. All website pages here are test fixtures."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'workbench'), str(ROOT / 'motion/tools')]
from capture import find_chrome
import accounts_browser as account


def test_redirects():
    login = account.PLAT['bili']['login']
    creator = account.PLAT['bili']['pages'][0]
    with sync_playwright() as pw:
        chromium = pw.chromium.launch(executable_path=find_chrome())
        for case in ('redirect', 'new_tab', 'original_closed', 'no_redirect',
                     'already_signed_in', 'unrelated', 'no_session', 'stale', 'close'):
            ctx = chromium.new_context()
            ctx.route('**/*', lambda route: route.fulfill(content_type='text/html', body='<p>Local test</p>'))
            page = ctx.new_page()
            page.goto(login)
            previous = case in ('already_signed_in', 'stale')
            if case not in ('no_session', 'close'):
                ctx.add_cookies([{'name': 'SESSDATA', 'domain': '.bilibili.com', 'path': '/', 'value': 'test'}])
            if case in ('new_tab', 'original_closed'):
                ctx.new_page().goto(creator)
                if case == 'original_closed':
                    page.close()
            elif case == 'unrelated':
                page.goto('https://example.invalid/?site=bilibili.com')
            elif case in ('redirect', 'no_session', 'already_signed_in'):
                page.evaluate('target => { setTimeout(() => location.replace(target), 40) }', creator)
            elif case == 'close':
                page.close()
            result = account.wait_for_login(ctx, 'bili', previous, timeout=1.2)
            assert result['ok'] == (case not in ('unrelated', 'no_session', 'stale', 'close')), (case, result)
            assert 'url' not in result and 'SESSDATA' not in str(result)
            ctx.close()
        chromium.close()


if __name__ == '__main__':
    test_redirects()
