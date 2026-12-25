#!/usr/bin/env python3
"""Regression tests for tools/update_downloads.py (no network: pub.dev is mocked).
Run: python3 tools/test_update_downloads.py
"""
import base64, contextlib, datetime, io, json, os, runpy, shutil, tempfile, unittest, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PER_DAY = 10   # constant downloads a day, so every rolling 7-day window holds 70


class Fake:
    def __init__(self, newest): self.newest = newest
    def read(self):
        d = {'newestDate': self.newest + 'T00:00:00.000Z', 'totalWeeklyDownloads': [7 * PER_DAY] * 52}
        return ('<div data-downloads-chart-points="%s"></div>' % base64.b64encode(json.dumps(d).encode()).decode()).encode()


class UpdateDownloadsTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.mkdir(os.path.join(self.root, 'tools'))
        shutil.copy(os.path.join(HERE, 'update_downloads.py'), os.path.join(self.root, 'tools'))
        with open(os.path.join(self.root, 'index.html'), 'w', encoding='utf8') as f:
            f.write('<a class="card" data-n="pkg"></a><div><b id="dl-total" data-total="0" title="">0</b><span>downloads in total</span></div>')
        self.real = urllib.request.urlopen

    def tearDown(self):
        urllib.request.urlopen = self.real
        shutil.rmtree(self.root)

    def run_on(self, newest):
        urllib.request.urlopen = lambda *a, **k: Fake(newest)
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(os.path.join(self.root, 'tools', 'update_downloads.py'), run_name='__main__')
        h = json.load(open(os.path.join(self.root, 'tools', 'downloads_history.json'), encoding='utf8'))
        return sum(h['pkg'].values())

    def true_total(self, first, newest):   # downloads from the first window's start to newest
        days = (datetime.date.fromisoformat(newest) - datetime.date.fromisoformat(first)).days
        return 52 * 7 * PER_DAY + days * PER_DAY

    def test_runs_on_different_weekdays_do_not_double_count(self):
        self.assertEqual(self.run_on('2026-12-22'), self.true_total('2026-12-22', '2026-12-22'))
        got, true = self.run_on('2026-12-24'), self.true_total('2026-12-22', '2026-12-24')
        self.assertLessEqual(got, true)                    # never counts a day twice
        self.assertGreater(got, true - 7 * PER_DAY)        # misses less than a week at the seam

    def test_aligned_runs_keep_weeks_that_left_the_window(self):
        self.run_on('2026-12-22')
        self.assertEqual(self.run_on('2027-01-05'), self.true_total('2026-12-22', '2027-01-05'))

    def test_misaligned_run_after_a_long_gap(self):
        self.run_on('2026-12-22')
        got, true = self.run_on('2027-03-03'), self.true_total('2026-12-22', '2027-03-03')
        self.assertLessEqual(got, true)
        self.assertGreater(got, true - 7 * PER_DAY)

    def repeated(self, gap, runs):
        first = datetime.date(2026, 12, 22)
        for i in range(runs):
            newest = (first + datetime.timedelta(days=gap * i)).isoformat()
            got = self.run_on(newest)
        return got, self.true_total(first.isoformat(), newest)

    def test_daily_runs_keep_days_that_left_the_window(self):
        got, true = self.repeated(1, 61)                 # 60 days leave the window, one a day
        self.assertAlmostEqual(got, true, delta=1)

    def test_odd_gap_runs_do_not_lose_seam_days(self):
        for gap, runs in ((3, 30), (10, 12), (7, 10)):
            self.tearDown(); self.setUp()
            got, true = self.repeated(gap, runs)
            self.assertAlmostEqual(got, true, delta=1, msg='gap %d' % gap)

    def test_page_total_keeps_growing_with_daily_runs(self):
        self.repeated(1, 40)
        html = open(os.path.join(self.root, 'index.html'), encoding='utf8').read()
        self.assertIn('data-total="%d"' % self.true_total('2026-12-22', '2027-01-30'), html)


if __name__ == '__main__':
    unittest.main()
