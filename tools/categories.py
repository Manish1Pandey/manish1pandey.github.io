#!/usr/bin/env python3
"""Package categories on the home page, grouped the way fluttergems.dev groups packages.
Writes each card's data-c (its category slugs) and the options of the Category select in the toolbar (between the
<!-- cat --> markers). Run after tools/lucia_cards.py and before the page builders whenever a package is added:
  python3 tools/categories.py
"""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'index.html')

# fluttergems.dev's top-level groups, in its order, plus State Management on its own (fluttergems.dev keeps it
# inside Architecture & Infrastructure as "Dependency Injection & State Management").
GROUPS = [
    ('user-journey', 'User Journey'),
    ('ai-ml-games', 'ChatGPT, AI, ML & Game Development'),
    ('functionality', 'Functionality'),
    ('storage', 'Storage'),
    ('scanning-printing', 'Scanning & Printing'),
    ('ui-theme-color', 'UI, Theme & Color'),
    ('networking', 'Networking, Sensors, Communication & APIs'),
    ('social-chat', 'Social Media, Chat & Communication'),
    ('multimedia', 'Multimedia'),
    ('navigation', 'Navigation, Search & Sharing'),
    ('components', 'Components'),
    ('scrollables', 'Scrollables'),
    ('user-input', 'User Input, Form & Settings'),
    ('text-icons-keyboard', 'Text, Icons & Keyboard'),
    ('date-time', 'Date, Time and Calendar'),
    ('canvas-animation', 'Canvas, Visualization & Animation'),
    ('developer-tools', 'Developer Tools'),
    ('state-management', 'State Management'),
    ('architecture', 'Architecture & Infrastructure'),
    ('payment', 'Payment & Rewards'),
    ('file-formats', 'File Formats'),
    ('platform', 'Platform Specific Tools & Utilities'),
    ('helpers', 'Helpers and Utilities'),
    ('ecosystem', 'Ecosystem'),
]

# Each package's groups, with the fluttergems.dev category it matches in the comment.
MAP = {
    'flutter_rich_notifications': ['social-chat'],                    # Messaging & Push Notification
    'interactive_keyboard_dismiss': ['text-icons-keyboard'],          # Keyboard
    'flutter_control_center': ['platform'],                           # Android/iOS Device Software & Hardware
    'wear_os_tiles': ['platform'],                                    # TV, Watch & Cars
    'input_language': ['text-icons-keyboard', 'functionality'],       # Keyboard; Localization
    'mobius_carousel': ['multimedia'],                                # Carousel or Cover Flow
    'scroll_transition': ['scrollables', 'canvas-animation'],         # Scrollable; Animation & Transition
    'material_defaults': ['ui-theme-color'],                          # Design System
    'middle_click_autoscroll': ['scrollables', 'platform'],           # Scrollable; Desktop
    'universal_spell_check': ['user-input', 'text-icons-keyboard'],   # Form; Parsing & Other Text Utilities
    'web_update_guard': ['user-journey', 'platform'],                 # App Update; Flutter Web
    'native_proxy_resolver': ['networking'],                          # HTTP Client & Utilities
    'aether_thread': ['architecture', 'developer-tools'],             # Flutter Framework; Performance
    'morphos_ui': ['canvas-animation'],                               # Animation & Transition
    'tap_exchange': ['networking', 'navigation'],                     # NFC, Bluetooth & Communication; Sharing
    'lucia': ['state-management', 'architecture'],                                        # Dependency Injection & State Management
    'flutter_lucia': ['state-management', 'architecture'],
    'lucia_prime': ['state-management', 'architecture'],
    'lucia_router': ['navigation'],                                   # Routing
    'lucia_net': ['networking'],                                      # HTTP Client & Utilities
    'lucia_grpc': ['networking'],                                     # WebSocket & RPC
    'lucia_paths': ['storage', 'helpers'],                            # File, Folder & Path Utilities
    'lucia_test': ['developer-tools'],                                # Testing
    'lucia_lint': ['developer-tools'],                                # Linter
}

home = open(PATH, encoding='utf8').read()
names = re.findall(r'<article class="card" data-n="([a-z_0-9]+)"', home)
missing = [n for n in names if n not in MAP]
if missing:
    raise SystemExit('no category for: ' + ', '.join(missing))
slugs = {s for s, _ in GROUPS}
for n, cs in MAP.items():
    assert set(cs) <= slugs, n


def tag(m):
    # data-c goes last: other tools read data-n, data-b, data-p and data-live in that order
    t = re.sub(r' data-c="[^"]*"', '', m.group(0))
    return t[:-1] + ' data-c="%s">' % ' '.join(MAP[m.group(1)])


home = re.sub(r'<article class="card" data-n="([a-z_0-9]+)"[^>]*>', tag, home)

count = {s: sum(s in MAP[n] for n in names) for s, _ in GROUPS}
opts = '<option value="all">All categories</option>' + ''.join(
    '<option value="%s"%s>%s (%d)</option>' % (s, '' if count[s] else ' disabled', html.escape(label), count[s])
    for s, label in GROUPS)
select = ('<!-- cat --><label class="sort cat"><span class="visually-hidden" style="position:absolute;width:1px;height:1px;'
          'overflow:hidden;clip:rect(0 0 0 0)">Package category</span><select id="cat" aria-label="Package category">'
          + opts + '</select><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></label><!-- /cat -->')
if '<!-- cat -->' in home:
    home = re.sub(r'<!-- cat -->.*?<!-- /cat -->', lambda m: select, home, flags=re.S)
else:
    home = home.replace('      <label class="sort">', '      ' + select + '\n      <label class="sort">', 1)
open(PATH, 'w', encoding='utf8').write(home)
print('categories: %d packages in %d of %d groups' % (len(names), sum(1 for v in count.values() if v), len(GROUPS)))
