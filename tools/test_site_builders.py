#!/usr/bin/env python3
"""Regression tests for tools/build_package_pages.py and tools/lucia_cards.py (no network: pub.dev and gh are mocked).
Run: python3 tools/test_site_builders.py
"""
import io, json, os, re, runpy, shutil, subprocess, tarfile, tempfile, unittest, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ARCHIVE = 'https://pub.dev/api/archives/%s-1.0.0.tar.gz'


def tarball(readme):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        for name, text in (('pubspec.yaml', 'name: x\n'), ('README.md', readme)):
            data = text.encode()
            info = tarfile.TarInfo(name); info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


class Resp(io.BytesIO):
    pass


def fake_urlopen(url, *a, **k):
    m = re.fullmatch(r'https://pub\.dev/api/packages/([a-z0-9_]+)', url)
    if m:
        return Resp(json.dumps({'latest': {'version': '1.0.0', 'archive_url': ARCHIVE % m.group(1),
                                           'pubspec': {'description': 'A package.'}}}).encode())
    if re.fullmatch(r'https://pub\.dev/api/packages/[a-z0-9_]+/score', url):
        return Resp(json.dumps({'tags': ['platform:android', 'platform:web']}).encode())
    m = re.fullmatch(ARCHIVE.replace('.', r'\.').replace('%s', '([a-z0-9_]+)'), url)
    if m:
        return Resp(tarball('# %s\n\nRELEASED-README-TEXT <img src="doc/shot.png"> <a href="CHANGELOG.md">log</a>\n' % m.group(1)))
    raise AssertionError('unexpected fetch ' + url)


class Builders(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.mkdir(os.path.join(self.root, 'tools'))
        for f in ('build_package_pages.py', 'lucia_cards.py'):
            shutil.copy(os.path.join(HERE, f), os.path.join(self.root, 'tools'))
        shutil.copy(os.path.join(SITE, 'index.html'), self.root)
        with open(os.path.join(self.root, 'sitemap.xml'), 'w') as f:
            f.write('<urlset>\n</urlset>\n')
        self.real_open, self.real_run = urllib.request.urlopen, subprocess.run
        urllib.request.urlopen = fake_urlopen
        self.gh_calls = []

        def fake_run(args, input=None, **k):
            self.gh_calls.append(args)
            m = re.fullmatch(r'repos/Manish1Pandey/(\w+)/git/ref/tags/(.+)', args[2]) if args[:2] == ['gh', 'api'] else None
            if m:   # release tags on GitHub: only these two exist
                ok = (m.group(1), m.group(2)) in (('Lucia', 'lucia_prime-v1.0.0'), ('mobius_carousel', 'v1.0.0'))
                return subprocess.CompletedProcess(args, 0 if ok else 1, 'refs/tags/' + m.group(2) if ok else '', '' if ok else 'Not Found')
            if args[:3] == ['gh', 'api', 'markdown']:
                out = '<p>%s</p>' % json.loads(input)['text']
            elif args[0] == 'gh':   # the README of GitHub HEAD: may document unreleased changes
                out = '# pkg\n\nUNRELEASED-HEAD-README-TEXT\n'
            else:   # pwa.py
                out = ''
            return subprocess.CompletedProcess(args, 0, out, '')
        subprocess.run = fake_run

    def tearDown(self):
        urllib.request.urlopen, subprocess.run = self.real_open, self.real_run
        shutil.rmtree(self.root)

    def read(self, *p):
        return open(os.path.join(self.root, *p), encoding='utf8').read()

    def test_package_page_shows_readme_of_the_released_version(self):
        runpy.run_path(os.path.join(self.root, 'tools', 'build_package_pages.py'), run_name='__main__')
        page = self.read('packages', 'lucia_prime', 'index.html')
        self.assertTrue('RELEASED-README-TEXT' in page, 'README of the release missing')
        self.assertFalse('UNRELEASED-HEAD-README-TEXT' in page, 'README of GitHub HEAD shown')
        self.assertIn('lucia_prime: ^1.0.0', page)

    def test_readme_links_and_images_point_at_the_release_tag(self):
        runpy.run_path(os.path.join(self.root, 'tools', 'build_package_pages.py'), run_name='__main__')
        page = self.read('packages', 'lucia_prime', 'index.html')
        self.assertIn('src="https://raw.githubusercontent.com/Manish1Pandey/Lucia/lucia_prime-v1.0.0/packages/lucia_prime/doc/shot.png"', page)
        self.assertIn('href="https://github.com/Manish1Pandey/Lucia/blob/lucia_prime-v1.0.0/packages/lucia_prime/CHANGELOG.md"', page)
        page = self.read('packages', 'mobius_carousel', 'index.html')
        self.assertIn('src="https://raw.githubusercontent.com/Manish1Pandey/mobius_carousel/v1.0.0/doc/shot.png"', page)
        self.assertIn('href="https://github.com/Manish1Pandey/mobius_carousel/blob/v1.0.0/CHANGELOG.md"', page)
        # no release tag on GitHub: HEAD is all there is
        page = self.read('packages', 'lucia_paths', 'index.html')
        self.assertIn('href="https://github.com/Manish1Pandey/Lucia/blob/HEAD/packages/lucia_paths/CHANGELOG.md"', page)

    def test_home_meta_descriptions_follow_the_card_count(self):
        home = self.read('index.html')
        home = re.sub(r'(<meta (?:name="description"|property="og:description") content=")\w+', r'\1Fourteen', home)
        open(os.path.join(self.root, 'index.html'), 'w', encoding='utf8').write(home)
        runpy.run_path(os.path.join(self.root, 'tools', 'lucia_cards.py'), run_name='__main__')
        home = self.read('index.html')
        cards = len(re.findall(r'<article class="card"', home))
        self.assertFalse('Fourteen' in home, 'spelled-out count left in a meta description')
        self.assertIn('<meta name="description" content="%d production-ready' % cards, home)
        self.assertIn('<meta property="og:description" content="%d production-ready' % cards, home)


if __name__ == '__main__':
    unittest.main()
