"""Command line shared by every theme's build_themes.py.

  python3 build_themes.py                  build every variant (Desktop + Android) and preview.html
  python3 build_themes.py get KEY          print a key's value in the master
  python3 build_themes.py set KEY VALUE    change a key in the master, then rebuild all
        (give accent colors in the master's own hue; they rotate per variant)
  python3 build_themes.py --only NAME      build just one variant (no preview)
  python3 build_themes.py screenshots      previews/<variant>.png from preview.html (add --only NAME for one)
"""
import sys

from .android import build_android
from .desktop import build_desktop, master_hue, read_lines, set_key, values
from .preview import write_preview
from .screenshots import write_screenshots


def build(theme, only=None):
    lines = read_lines(theme)
    base_hue = master_hue(theme, values(lines))
    built, android = {}, {}
    for name, spec in theme.variants.items():
        if only and name != only:
            continue
        built[name] = build_desktop(theme, name, spec, lines, base_hue)
        hue = base_hue if spec.get('hue') is None else spec['hue']
        android[name] = build_android(theme, name, spec, built[name], hue)
        print(f'built desktop/{theme.prefix}{name}.tdesktop-theme + android/{theme.prefix}{name}.attheme')
    if not only:
        write_preview(theme, built, android)
        print('wrote preview.html')


def run(theme, argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ['get']:
        print(values(read_lines(theme)).get(argv[1], '(not set)'))
        return
    if argv[:1] == ['set']:
        set_key(theme, argv[1], argv[2])
        argv = argv[3:]
    only = argv[argv.index('--only') + 1] if '--only' in argv else None
    if argv[:1] == ['screenshots']:
        write_screenshots(theme, only)
        return
    build(theme, only)
