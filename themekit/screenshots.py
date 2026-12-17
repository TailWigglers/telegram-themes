"""previews/<variant>.png: one screenshot per variant, taken from preview.html.

  python3 build_themes.py screenshots [--only NAME]

Needs Pillow and Firefox or a Chromium-based browser (Chromium, Chrome, Brave, Edge);
set $BROWSER to pick one. Each variant's section of preview.html is shown on its own in a
headless browser, captured, and cropped to its content with a small margin.
"""
import os
import shutil
import subprocess
import tempfile

BROWSERS = ('firefox', 'chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable',
            'brave', 'brave-browser', 'microsoft-edge')
BG = (0x26, 0x26, 0x26)     # preview.html's page background
MARGIN = 16                 # px of page background kept around the content
WINDOW = (1800, 1200)       # big enough for any section; cropped afterwards


def find_browser():
    for name in ([os.environ['BROWSER']] if os.environ.get('BROWSER') else []) + list(BROWSERS):
        path = shutil.which(name)
        if path:
            return path
    raise SystemExit('screenshots: no Firefox or Chromium-based browser found (set $BROWSER to one)')


def isolate(html, name):
    """preview.html with only `name`'s section visible, its heading hidden, at the top left."""
    style = (f'<style>section:not(#{name}),h2{{display:none}}'
             f'body{{margin:{MARGIN}px}}section{{margin:0}}</style>')
    return html.replace('</head>', style + '</head>', 1)


def crop(path):
    from PIL import Image, ImageChops
    img = Image.open(path).convert('RGB')
    box = ImageChops.difference(img, Image.new('RGB', img.size, BG)).getbbox()
    if not box:
        raise SystemExit(f'screenshots: {path} came out empty')
    l, t, r, b = box
    img.crop((max(l - MARGIN, 0), max(t - MARGIN, 0), r + MARGIN, b + MARGIN)).save(path, optimize=True)


def capture(browser, page, png, tmp):
    if 'firefox' in os.path.basename(browser):
        cmd = [browser, '--headless', '--no-remote', '--profile', os.path.join(tmp, 'profile'),
               '--screenshot', png, f'--window-size={WINDOW[0]},{WINDOW[1]}', 'file://' + page]
        os.makedirs(cmd[4], exist_ok=True)
    else:
        cmd = [browser, '--headless=new', '--disable-gpu', '--hide-scrollbars',
               '--no-first-run', '--no-default-browser-check',
               f'--user-data-dir={os.path.join(tmp, "profile")}', '--force-device-scale-factor=1',
               f'--window-size={WINDOW[0]},{WINDOW[1]}', f'--screenshot={png}', 'file://' + page]
    try:
        subprocess.run(cmd, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise SystemExit(f'screenshots: {os.path.basename(browser)} hung; try another via $BROWSER')
    if not os.path.exists(png):
        raise SystemExit(f'screenshots: {os.path.basename(browser)} wrote no image')


def write_screenshots(theme, only=None):
    preview = theme.path('preview.html')
    if not os.path.exists(preview):
        raise SystemExit('screenshots: build first, preview.html is missing')
    with open(preview, encoding='utf-8') as f:
        html = f.read()
    browser = find_browser()
    out = theme.path('previews')
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name in theme.variants:
            if only and name != only:
                continue
            page = os.path.join(tmp, f'{name}.html')
            with open(page, 'w', encoding='utf-8') as f:
                f.write(isolate(html, name))
            png = os.path.join(out, f'{name}.png')
            if os.path.exists(png):
                os.remove(png)
            capture(browser, page, png, tmp)
            crop(png)
            print(f'wrote previews/{name}.png')
