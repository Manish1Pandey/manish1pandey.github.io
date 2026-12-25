#!/usr/bin/env python3
"""Refresh the "downloads in total" number on the home page (index.html).

pub.dev's API only gives a 30-day count. Each package's pub.dev score page carries the last 52
weekly download counts (newest first). Each run stores those weeks in tools/downloads_history.json,
so weeks that later fall out of pub.dev's window still count (weeks the new fetch covers are replaced,
never added twice, whatever weekday the run falls on); the total is the sum of every stored
week, and it writes that into index.html. Run it at least once every 52 weeks, then commit:
  python3 tools/update_downloads.py && git add index.html tools/downloads_history.json && git commit -m "Downloads: refresh total" && git push
The number only grows, so the page shows it as a minimum (e.g. "6.2k+").
"""
import base64, datetime, json, math, os, re, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
page = os.path.join(ROOT, 'index.html')
html = open(page, encoding='utf8').read()
names = sorted(set(re.findall(r'class="card[^"]*" data-n="([^"]+)"', html)))
HIST = os.path.join(ROOT, 'tools', 'downloads_history.json')
hist = json.load(open(HIST, encoding='utf8')) if os.path.exists(HIST) else {}   # {package: {week date: downloads}}
total, newest = 0, ''
for n in names:
    req = urllib.request.Request('https://pub.dev/packages/%s/score' % n, headers={'User-Agent': 'flutterdev.in downloads refresh'})
    s = urllib.request.urlopen(req, timeout=30).read().decode()
    j = json.loads(base64.b64decode(re.search(r'data-downloads-chart-points="([^"]+)"', s).group(1)))
    end = datetime.date.fromisoformat(j['newestDate'][:10])
    counts = j['totalWeeklyDownloads']   # index 0 is the newest week
    # pub.dev's weeks are rolling 7-day windows ending on newestDate, which moves every day, so a
    # later run's weeks need not line up with the stored ones. The fetch covers the days
    # (start, end] with start = end - 7*len(counts). Stored weeks that end on or before start are
    # kept whole; stored weeks after start are replaced by the fetch. A stored week (k-7, k] cut by
    # the seam keeps only its share of days before start (pro rata), stored under the key start, so
    # the days that just left pub.dev's window are kept on every run (daily runs included) and no day
    # is counted twice. Keys are dates in ISO form, so string order is date order.
    start_d = end - datetime.timedelta(weeks=len(counts))
    start = start_d.isoformat()
    weeks, seam = {}, 0.0
    for k, v in hist.get(n, {}).items():
        if k <= start:
            weeks[k] = v
        else:
            lost = (start_d - (datetime.date.fromisoformat(k) - datetime.timedelta(days=7))).days
            if lost > 0: seam += v * lost / 7
    if seam: weeks[start] = round(weeks.get(start, 0) + seam, 2)
    for i, c in enumerate(counts):
        if c: weeks[(end - datetime.timedelta(weeks=i)).isoformat()] = c
    hist[n] = weeks
    t = int(sum(weeks.values())); total += t; newest = max(newest, j['newestDate'])
    print('%-30s %6d' % (n, t))

def short(n):  # rounded DOWN, so "6.2k+" is always true
    if n >= 1e6: return ('%.1f' % (math.floor(n / 1e5) / 10)).rstrip('0').rstrip('.') + 'M+'
    if n >= 1e3: return ('%.1f' % (math.floor(n / 100) / 10)).rstrip('0').rstrip('.') + 'k+'
    return str(n)

old = re.search(r'id="dl-total" data-total="(\d+)"', html)
total = max(total, int(old.group(1)) if old else 0)   # never show less than before
json.dump(hist, open(HIST, 'w', encoding='utf8'), indent=1, sort_keys=True)
week = datetime.date.fromisoformat(newest[:10]).strftime('%-d %b %Y') if newest else ''
title = '%s downloads since the first release of each package, from pub.dev (counted to the week of %s)' % (format(total, ','), week)
stat = '<div><b id="dl-total" data-total="%d" title="%s">%s</b><span>downloads in total</span></div>' % (total, title, short(total))
new, k = re.subn(r'<div><b id="dl-total"[^>]*>[^<]*</b><span>[^<]*</span></div>', stat, html, count=1)
assert k == 1, 'stat not found in index.html'
open(page, 'w', encoding='utf8').write(new)
print('TOTAL', total, '->', short(total), '| week of', week)
