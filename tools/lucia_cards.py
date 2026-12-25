#!/usr/bin/env python3
"""Write the Lucia package cards into the home grid, between the <!-- lucia --> markers (added after the last card on
the first run), and keep the package counts on the home page in step with the number of cards.
Versions and descriptions come from pub.dev. Re-run after a Lucia release, then the usual rebuild order:
  python3 tools/lucia_cards.py
"""
import html, json, os, re, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'index.html')
REPO = 'https://github.com/Manish1Pandey/Lucia/tree/main/packages/'
PLAT = [('android', 'Android'), ('ios', 'iOS'), ('macos', 'macOS'), ('windows', 'Windows'), ('linux', 'Linux'), ('web', 'Web')]

k = lambda s: '<span class="k">%s</span>' % s
c = lambda s: '<span class="c">%s</span>' % s
s_ = lambda s: '<span class="s">%s</span>' % html.escape(s)
f = lambda s: '<span class="f">%s</span>' % s
d = lambda s: '<span class="d">%s</span>' % html.escape(s)

# (name, blurb, code shown on the card)
CARDS = [
    ('lucia', 'State management in pure Dart: plain store classes, async states and derived values, no code generation.',
     f"""{k('class')} {c('Counter')} {k('extends')} {c('Store')}&lt;{c('int')}&gt; {{
  {c('Counter')}() : {k('super')}(0);
  {k('void')} {f('increment')}() =&gt; {f('set')}(state + 1);
}}"""),
    ('flutter_lucia', 'Flutter widgets for Lucia: Scope, Watch and React rebuild only what changed.',
     f"""{c('Scope')}.{f('watch')}(
  {c('Counter')}.new,
  (counter) =&gt; {c('Text')}({s_("'Count: ${counter.state}'")}),
);"""),
    ('lucia_prime', 'All of Lucia in one dependency: state, widgets, routing, networking, gRPC, folders and test helpers.',
     f"""{k('import')} {s_("'package:lucia_prime/lucia_prime.dart'")};
{d('// Store, Scope, Watch, Nav, Net,')}
{d('// GrpcChannel ... in one import')}"""),
    ('lucia_router', 'Typed screens without code generation, guards that follow your stores, tabs and dialogs.',
     f"""{k('final')} home = {c('Screen')}({s_("'/'")}, () =&gt; {k('const')} {c('Text')}({s_("'Home'")}));
{k('final')} about = {c('Screen')}({s_("'/about'")}, () =&gt; {k('const')} {c('Text')}({s_("'About'")}));
{k('final')} nav = {c('Nav')}(screens: [home, about]);
{c('WidgetsApp')}.{f('router')}(routerConfig: nav);"""),
    ('lucia_net', 'HTTP for Lucia: typed JSON, retry, cancellation tied to store tasks, interceptors and cache.',
     f"""{k('final')} net = {c('Net')}(baseUrl: {s_("'https://api.example.com/v1'")});
{k('final')} me = {k('await')} net.{f('get')}&lt;{c('Map')}&lt;{c('String')}, {k('dynamic')}&gt;&gt;({s_("'/me'")});
{f('print')}({s_("'Signed in as ${me['name']}'")});"""),
    ('lucia_grpc', 'gRPC client with its own HTTP/2 and HPACK: unary and streaming calls, deadlines, retries, gzip.',
     f"""{k('final')} channel = {c('Http2Channel')}({s_("'api.example.com'")});
{k('final')} reply = {k('await')} {c('GreeterClient')}(channel)
    .{f('sayHello')}({c('HelloRequest')}()..name = {s_("'Ada'")});
{f('print')}(reply.message);"""),
    ('lucia_paths', "The app's own data and cache folders on every native platform; opens Lucia's file storage in one call.",
     f"""{c('WidgetsFlutterBinding')}.{f('ensureInitialized')}();
{c('Lucia')}.storage = {k('await')} {f('fileStorageInAppData')}();
{d('// Persist now saves to the app folder')}"""),
    ('lucia_test', 'Test helpers for Lucia stores: storeTest, whenStates and pumpWithStores for widget tests.',
     f"""{f('storeTest')}&lt;{c('Counter')}&gt;({s_("'increments'")},
  build: {c('Counter')}.new,
  act: (s) =&gt; s.{f('increment')}(),
  expect: [1]);"""),
    ('lucia_lint', 'IDE diagnostics and quick fixes for Lucia, as a Dart analyzer plugin.',
     f"""{d('# analysis_options.yaml')}
{k('plugins')}:
  {k('lucia_lint')}: ^VERSION
{d('# hints + quick fixes in your IDE')}"""),
]


def card(i, name, blurb, code):
    pub = json.load(urllib.request.urlopen('https://pub.dev/api/packages/' + name))['latest']
    ver = pub['version']
    tags = json.load(urllib.request.urlopen('https://pub.dev/api/packages/%s/score' % name))['tags']
    plats = [(p, label) for p, label in PLAT if 'platform:' + p in tags]
    b = html.escape(blurb)
    return f"""        <article class="card" data-n="{name}" data-b="{b.lower()}" data-p="{' '.join(p for p, _ in plats)}" data-live="0" style="--i:{i}">
          <div class="media code" aria-hidden="true"><span class="mtag">Lucia</span><pre>{code.replace('VERSION', ver)}</pre></div>
          <div class="c-top">
            <h3><a href="/packages/{name}/">{name}</a></h3>
            <span class="ver">{ver}</span>
          </div>

          <p class="blurb">{b}</p>
          <div class="pls">{''.join('<span class="pl">%s</span>' % label for _, label in plats)}</div>
          <div class="dep"><code>{name}: ^{ver}</code><button class="cp" data-c="{name}: ^{ver}" aria-label="Copy dependency for {name}">Copy</button></div>
          <div class="c-foot"><a href="https://pub.dev/packages/{name}">pub.dev</a><a href="{REPO}{name}">Source</a><span class="pts">160/160</span></div>
        </article>
"""


home = open(PATH, encoding='utf8').read()
home = re.sub(r'        <!-- lucia -->\n.*?        <!-- /lucia -->\n', '', home, flags=re.S)
others = len(re.findall(r'<article class="card"', home))
block = '        <!-- lucia -->\n' + ''.join(card(others + j, *x) for j, x in enumerate(CARDS)) + '        <!-- /lucia -->\n'
end = home.index('    <p class="empty" id="empty">')
end = home.rindex('    </div>\n', 0, end)
home = home[:end] + block + home[end:]

total = others + len(CARDS)
home = re.sub(r'(<b>)\d+(</b> packages on pub\.dev)', r'\g<1>%d\2' % total, home)
home = re.sub(r'(<div><b>)\d+(</b><span>published packages)', r'\g<1>%d\2' % total, home)
home = re.sub(r'(Showing all <b>)\d+(</b> packages)', r'\g<1>%d\2' % total, home)
home = re.sub(r'(flutterdev\.in — Flutter packages, built for production\. )\d+( packages)', r'\g<1>%d\2' % total, home)
# meta description + og:description open with the count (digits or a spelled-out word): keep them in step too
home = re.sub(r'(<meta (?:name="description"|property="og:description") content=")(?:\d+|[A-Z][a-z]+(?:-[a-z]+)?)( production-ready)', r'\g<1>%d\2' % total, home)
open(PATH, 'w', encoding='utf8').write(home)
print('home: %d Lucia cards, %d packages in all' % (len(CARDS), total))
