"""Account binding uses an isolated browser with local responses, never a user's profile."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'workbench'), str(ROOT / 'motion/tools')]
import accounts as accounts
import review


class AccountTests(unittest.TestCase):
    def test_empty_and_manual_only(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(accounts, 'ROOT', Path(folder)), \
                patch.object(accounts, 'DATA', Path(folder) / 'accounts.json'):
            empty = review.accounts()
            self.assertFalse(empty['mock'])
            self.assertEqual(empty['accounts'], [])
            self.assertEqual(empty['manual'], [])
            accounts.add_income({'platform': 'B站', 'src': '手工录入', 'month': '2026-01', 'amount': 42})
            saved = review.accounts()
            self.assertEqual(saved['accounts'][0]['income'][0]['items'][0]['amount'], 42)
            self.assertEqual(saved['manual'][0]['amount'], 42)
            self.assertFalse(accounts.status()['platforms'][2]['bound'])

    def test_login_and_sync_have_separate_states(self):
        def run(args, timeout):
            if args[0] == 'login':
                self.assertFalse(accounts.status()['platforms'][2]['bound'])
                return {'ok': True}
            status = accounts.status()['platforms'][2]
            self.assertTrue(status['bound'])
            self.assertIn('读取', status['busy'])
            return {'ok': True, 'n': 0}

        with tempfile.TemporaryDirectory() as folder, patch.object(accounts, 'ROOT', Path(folder)), \
                patch.object(accounts, 'DATA', Path(folder) / 'accounts.json'), \
                patch.object(accounts, 'RAW', Path(folder) / 'raw'), \
                patch.object(accounts, 'browser_ready', return_value=True), \
                patch.object(accounts, '_run', side_effect=run):
            accounts.bind({}, 'bili')
            self.assertEqual(accounts.status()['platforms'][2]['busy'], '')
            self.assertTrue(accounts.status()['platforms'][2]['bound'])

    def test_wx_stays_busy_until_metrics_are_saved(self):
        real_save = accounts.save
        phases = []

        def save(data):
            phases.append(accounts.BUSY.get("wx"))
            real_save(data)

        def parse(plat, raw):
            phases.append(accounts.BUSY.get(plat))
            return {"name": "视频号测试", "fans": 123}

        with tempfile.TemporaryDirectory() as folder, patch.object(accounts, 'ROOT', Path(folder)), \
                patch.object(accounts, 'DATA', Path(folder) / 'accounts.json'), \
                patch.object(accounts, 'RAW', Path(folder) / 'raw'), \
                patch.object(accounts, 'browser_ready', return_value=True), \
                patch.object(accounts, '_run', return_value={'ok': True}), \
                patch.object(accounts, 'save', side_effect=save), \
                patch.object(accounts, 'parse_raw', side_effect=parse):
            accounts.bind({}, 'wx')
            self.assertEqual(phases, ['读取中', '读取中', '读取中'])
            with patch.object(accounts, 'load', wraps=accounts.load) as read:
                snapshot = accounts.review_snapshot()
                read.assert_called_once_with()
            wx = next(p for p in snapshot['binding']['platforms'] if p['key'] == 'wx')
            self.assertEqual(wx['busy'], '')
            self.assertEqual(wx['fans'], 123)
            self.assertEqual(snapshot['accounts'][0]['followers'][-1]['n'], wx['fans'])

    def test_read_error_clears_busy(self):
        stored = {'accounts': {'wx': {'bound_at': 'test'}}}
        with tempfile.TemporaryDirectory() as folder, patch.object(accounts, 'load', return_value=stored), \
                patch.object(accounts, 'browser_ready', return_value=True), \
                patch.object(accounts, 'RAW', Path(folder)/'raw'), \
                patch.object(accounts, '_run', side_effect=RuntimeError('读取中断')):
            with self.assertRaisesRegex(RuntimeError, '读取中断'):
                accounts.fetch({}, 'wx')
            self.assertNotIn('wx', accounts.BUSY)

    def test_browser_closed_releases_task(self):
        with patch.object(accounts, 'browser_ready', return_value=True), \
                patch.object(accounts, '_run', return_value={'ok': False, 'msg': '窗口关闭'}):
            with self.assertRaisesRegex(RuntimeError, '窗口关闭'):
                accounts.bind({}, 'bili')
            self.assertNotIn('bili', accounts.BUSY)


if __name__ == '__main__':
    unittest.main()
