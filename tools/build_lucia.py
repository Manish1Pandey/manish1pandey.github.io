#!/usr/bin/env python3
"""Build /lucia/, the page for the Lucia state management family, with the home page's styles, nav and footer.
The package list comes from the Lucia cards on the home page (tools/lucia_cards.py), so versions stay in step.
Live pub points load in the browser on each visit. Re-run after a Lucia release or a text change below:
  python3 tools/build_lucia.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
home = open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
style = re.search(r'<style>(.*?)</style>', home, re.S).group(1)
favicon = re.search(r'<link rel="icon" href="[^"]*">', home).group(0)
nav = re.search(r'<nav>.*?</nav>', home, re.S).group(0).replace('href="#packages"', 'href="/#packages"')
footer = re.search(r'<footer class="wrap">.*?</footer>', home, re.S).group(0)
theme_js = re.search(r"<script>\(function\(\)\{var r=document\.documentElement(?:(?!</script>).)*?getElementById\('tt'\).*?</script>",
                     open(os.path.join(ROOT, 'packages/mobius_carousel/index.html'), encoding='utf8').read(), re.S).group(0)
e = lambda s: html.escape(s, quote=True)

URL = 'https://flutterdev.in/lucia/'
GH = 'https://github.com/Manish1Pandey/Lucia'
SCORECARD = GH + '/blob/main/SCORECARD_DRAFT.md'
DESC = ('Lucia: state management for Flutter in plain Dart classes, with its own router, HTTP, gRPC, test helpers '
        'and lint rules. No code generation, no third-party dependencies, 160/160 pub points on every package.')

block = re.search(r'<!-- lucia -->(.*?)<!-- /lucia -->', home, re.S).group(1)
pk = re.findall(r'data-n="([a-z_0-9]+)"[\s\S]*?<span class="ver">([^<]*)</span>[\s\S]*?<p class="blurb">([^<]*)</p>', block)
ROLE = {'lucia': 'Core', 'flutter_lucia': 'Widgets', 'lucia_prime': 'Everything', 'lucia_router': 'Routing',
        'lucia_net': 'HTTP', 'lucia_grpc': 'gRPC', 'lucia_paths': 'Folders', 'lucia_test': 'Testing', 'lucia_lint': 'Lint'}
rows = ''.join(
    f'<a class="lp" href="/packages/{n}/" data-n="{n}"><span class="lp-role">{ROLE.get(n, "")}</span>'
    f'<span class="lp-name">{e(n)}</span><span class="lp-ver">v{e(v)}</span><span class="lp-b">{b}</span>'
    f'<span class="lp-pts">160/160</span></a>' for n, v, b in pk)
prime_ver = dict((n, v) for n, v, _ in pk).get('lucia_prime', '')
fl_ver = dict((n, v) for n, v, _ in pk).get('flutter_lucia', '')

k = lambda s: '<span class="k">%s</span>' % s
c = lambda s: '<span class="c">%s</span>' % s
s_ = lambda s: '<span class="s">%s</span>' % e(s)
f = lambda s: '<span class="f">%s</span>' % s
d = lambda s: '<span class="d">%s</span>' % e(s)
EXAMPLE = f"""{k('import')} {s_("'package:flutter/widgets.dart'")};
{k('import')} {s_("'package:flutter_lucia/flutter_lucia.dart'")};

{d('// State is a plain class. No code generation, no globals.')}
{k('class')} {c('Counter')} {k('extends')} {c('Store')}&lt;{c('int')}&gt; {{
  {c('Counter')}() : {k('super')}(0);
  {k('void')} {f('increment')}() =&gt; {f('set')}(state + 1);
}}

{k('void')} {f('main')}() =&gt; {f('runApp')}(
  {c('Directionality')}(
    textDirection: {c('TextDirection')}.ltr,
    {d('// Scope creates and disposes the store; only this Text rebuilds.')}
    child: {c('Scope')}.{f('watch')}(
      {c('Counter')}.new,
      (counter) =&gt; {c('Text')}({s_("'Count: ${counter.state}'")}),
    ),
  ),
);"""

POINTS = [
    ('Plain Dart classes', 'A store is a class with a state and methods that call <code>set</code>. Reads inside '
     '<code>Watch</code>, <code>Derived</code> and <code>Effect</code> subscribe on their own.'),
    ('Rebuilds only what changed', 'A change marks just the widgets that read it. <code>WatchText</code> updates a '
     'string in place without rebuilding the widget at all.'),
    ('Async, history and concurrency', 'Loading and error states, undo and time travel, and restartable or debounced '
     'tasks are built into the store, not added on.'),
    ('Router, HTTP and gRPC included', 'Optional packages for typed routes, JSON over HTTP with retry and cache, and a '
     'gRPC client with its own HTTP/2, all tied to store tasks.'),
    ('No third-party dependencies', 'Only the Dart SDK, Flutter and Dart-team packages. The gRPC client even brings its '
     'own HTTP/2 and HPACK.'),
    ('Works in Flutter DevTools', 'Stores and their changes show in Flutter DevTools, through the extension that comes '
     'with flutter_lucia; nothing extra to install.'),
]
points = ''.join(f'<div class="lf"><h3>{t}</h3><p>{b}</p></div>' for t, b in POINTS)

ld = [{'@context': 'https://schema.org', '@type': 'SoftwareSourceCode', 'name': 'Lucia', 'description': DESC, 'url': URL,
       'codeRepository': GH, 'programmingLanguage': 'Dart', 'runtimePlatform': 'Flutter',
       'license': 'https://opensource.org/licenses/MIT',
       'author': {'@type': 'Person', 'name': 'Manish Kumar Panday', 'url': 'https://flutterdev.in/'}},
      {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
          {'@type': 'ListItem', 'position': 1, 'name': 'flutterdev.in', 'item': 'https://flutterdev.in/'},
          {'@type': 'ListItem', 'position': 2, 'name': 'Lucia', 'item': URL}]}]

CSS = """
.lu{padding:44px 0 70px;}
.crumbs{font-size:13.5px; color:var(--mute); margin-bottom:18px;}
.crumbs a{color:var(--mute); text-decoration:none;} .crumbs a:hover{color:var(--brand);}
.lu-hero{display:grid; grid-template-columns:minmax(0,1fr) 300px; gap:48px; align-items:center;}
.lu-hero h1{font-family:var(--f-m); font-weight:700; font-size:clamp(40px,7vw,72px); letter-spacing:-.05em; margin:0 0 6px;}
.lu-hero .tag{font-size:clamp(19px,2.4vw,24px); font-weight:600; margin:0 0 14px; letter-spacing:-.01em;}
.lu-hero .lede{font-size:17.5px; color:var(--mute); max-width:640px; margin:0 0 22px; line-height:1.6;}
.lu-mask{justify-self:center; width:100%; max-width:300px;}
.lu-mask img{display:block; width:100%; height:auto;}
.lu-mask .m-light{display:none;} :root[data-t="light"] .lu-mask .m-light{display:block;} :root[data-t="light"] .lu-mask .m-dark{display:none;}
.lu-badges{display:flex; flex-wrap:wrap; gap:8px; margin-bottom:24px;}
.lu-badges span{font-size:13px; font-weight:600; padding:5px 11px; border-radius:999px; border:1px solid var(--line); background:var(--surf);}
.lu-badges .ok{color:var(--ok);}
.lu-actions{display:flex; flex-wrap:wrap; gap:10px;}
@media (max-width:860px){.lu-hero{grid-template-columns:minmax(0,1fr); gap:24px;} .lu-mask{order:-1; max-width:200px;}}
.lu h2{font-size:clamp(24px,3vw,30px); letter-spacing:-.02em; margin:64px 0 8px;}
.lu .sec-p{color:var(--mute); margin:0 0 20px; max-width:720px;}
.lu-code{border-radius:16px; border:1px solid var(--line); background:linear-gradient(180deg,#0c1118,#080b10); padding:20px 22px; overflow-x:auto;}
.lu-code pre{margin:0; font:13.5px/1.7 var(--f-m); color:#c9d4e3; white-space:pre;}
.lu-code .k{color:#ff8fb1;} .lu-code .c{color:#7fb8ff;} .lu-code .s{color:#a5e8a0;} .lu-code .f{color:#e9c46a;} .lu-code .d{color:#6f7b8e;}
.lu-feat{display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px;}
@media (max-width:900px){.lu-feat{grid-template-columns:repeat(auto-fill,minmax(260px,1fr));}}
.lf{border:1px solid var(--line); border-radius:14px; background:var(--surf); padding:18px;}
.lf h3{font-size:16.5px; margin:0 0 6px;} .lf p{margin:0; color:var(--mute); font-size:15px; line-height:1.55;}
.lf code{font-family:var(--f-m); font-size:.86em; background:var(--surf2); padding:1px 5px; border-radius:5px;}
.lu-pk{display:grid; gap:8px;}
.lp{display:grid; grid-template-columns:96px 170px 70px minmax(0,1fr) 70px; gap:14px; align-items:center; padding:13px 16px;
  border:1px solid var(--line); border-radius:12px; background:var(--surf); color:var(--ink); text-decoration:none; transition:border-color .16s;}
.lp:hover{border-color:color-mix(in srgb,var(--brand) 55%,var(--line));}
.lp-role{font:700 11px var(--f-m); letter-spacing:.08em; text-transform:uppercase; color:var(--mute);}
.lp-name{font-family:var(--f-m); font-weight:700; font-size:14.5px; overflow-wrap:anywhere;} .lp:hover .lp-name{color:var(--brand);}
.lp-ver{font:500 12.5px var(--f-m); color:var(--mute);} .lp-b{font-size:14.5px; color:var(--mute);}
.lp-pts{font:600 12.5px var(--f-m); color:var(--ok); text-align:right;}
@media (max-width:860px){.lp{grid-template-columns:1fr auto; gap:4px 12px;} .lp-role{grid-column:1/-1;} .lp-b{grid-column:1/-1;} .lp-pts{display:none;}}
.lu-inst{display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:14px;}
.lu-inst .box{border:1px solid var(--line); border-radius:14px; background:var(--surf); padding:16px;}
.lu-inst h3{font-size:15px; margin:0 0 4px;} .lu-inst p{margin:0 0 12px; color:var(--mute); font-size:14.5px;}
.lu-inst .dep{margin:0;}
.lu-proof{margin-top:64px; padding:24px; border-radius:16px; border:1px solid var(--line); background:var(--surf);
  display:flex; flex-wrap:wrap; gap:18px; align-items:center; justify-content:space-between;}
.lu-proof h2{margin:0 0 6px; font-size:22px;} .lu-proof p{margin:0; color:var(--mute); max-width:640px;}
"""

page = f"""<!DOCTYPE html>
<html lang="en" data-t="">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lucia · state management for Flutter, no code generation | flutterdev.in</title>
<meta name="description" content="{e(DESC)}">
<link rel="canonical" href="{URL}">
<meta name="theme-color" content="#07090d">
<meta property="og:type" content="website">
<meta property="og:site_name" content="flutterdev.in">
<meta property="og:title" content="Lucia · state management for Flutter">
<meta property="og:description" content="{e(DESC)}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://flutterdev.in/og.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{''.join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>' for o in ld)}
{favicon}
<style>{style}{CSS}</style>
</head>
<body>
{nav}
<main class="wrap lu">
  <div class="crumbs"><a href="/">flutterdev.in</a> &rsaquo; Lucia</div>
  <header class="lu-hero">
    <div>
      <h1>Lucia</h1>
      <p class="tag">State management for Flutter, in plain Dart classes.</p>
      <p class="lede">Stores are ordinary classes, widgets rebuild only where a value is read, and async states, undo,
      routing, HTTP and gRPC come in the same family. No code generation and no third-party dependencies.</p>
      <div class="lu-badges"><span class="ok">160/160 pub points, all {len(pk)} packages</span><span>0 third-party dependencies</span><span>No code generation</span><span>MIT</span></div>
      <div class="lu-actions"><a class="btn pri" href="#packages">See the packages <span class="arr">&#8594;</span></a><a class="btn sec" href="{GH}">Source on GitHub</a><a class="btn sec" href="https://pub.dev/packages/lucia">pub.dev</a></div>
    </div>
    <div class="lu-mask"><img class="m-dark" src="/media/lucia/mask-dark.webp" width="340" height="297" alt="The Lucia mask in India's tricolor"><img class="m-light" src="/media/lucia/mask-light.webp" width="340" height="297" alt="" aria-hidden="true"></div>
  </header>

  <h2>A counter in Lucia</h2>
  <p class="sec-p">The whole app: one store class, one widget that watches it.</p>
  <div class="lu-code"><pre>{EXAMPLE}</pre></div>

  <h2>What you get</h2>
  <p class="sec-p">Everything a Flutter app needs around its state, from one author, tested together.</p>
  <div class="lu-feat">{points}</div>

  <h2 id="packages">The packages</h2>
  <p class="sec-p">Take only what you need, or all of it in one line with <code>lucia_prime</code>.</p>
  <div class="lu-pk">{rows}</div>

  <h2>Install</h2>
  <div class="lu-inst">
    <div class="box"><h3>Everything</h3><p>State, widgets, router, HTTP, gRPC, folders and test helpers.</p>
      <div class="dep"><code>lucia_prime: ^{e(prime_ver)}</code><button class="cp" data-c="lucia_prime: ^{e(prime_ver)}" aria-label="Copy dependency for lucia_prime">Copy</button></div></div>
    <div class="box"><h3>Just state and widgets</h3><p>Add the other packages later, one by one.</p>
      <div class="dep"><code>flutter_lucia: ^{e(fl_ver)}</code><button class="cp" data-c="flutter_lucia: ^{e(fl_ver)}" aria-label="Copy dependency for flutter_lucia">Copy</button></div></div>
  </div>

  <section class="lu-proof">
    <div><h2>Measured, not claimed</h2><p>Every comparison with GetX, BLoC, Riverpod, Provider, MobX, signals and Redux is a
    benchmark in the repo, run the same way for every library, with the numbers and the method next to each row.</p></div>
    <a class="btn sec" href="{SCORECARD}">Read the scorecard &#8599;</a>
  </section>
</main>
{footer}
{theme_js}
<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "4321e47ebde948179272a962602c33a0"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""
os.makedirs(os.path.join(ROOT, 'lucia'), exist_ok=True)
open(os.path.join(ROOT, 'lucia', 'index.html'), 'w', encoding='utf8').write(page)
print('built lucia/ (%d packages)' % len(pk))

sm_path = os.path.join(ROOT, 'sitemap.xml'); sm = open(sm_path, encoding='utf8').read()
if URL not in sm:
    import time
    sm = sm.replace('\n</urlset>', '\n  <url><loc>%s</loc><lastmod>%s</lastmod><priority>0.9</priority></url>\n</urlset>' % (URL, time.strftime('%Y-%m-%d')))
    open(sm_path, 'w', encoding='utf8').write(sm)
