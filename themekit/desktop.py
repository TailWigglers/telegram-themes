"""Telegram Desktop: read the master .tdesktop-theme colors and write zipped variants."""
import os
import re
import zipfile

from .color import parse, rotate, to_oklch

LINE = re.compile(r'^(\s*)(\w+)(\s*:\s*)([^;]+?)(\s*;.*)$')
HEX = re.compile(r'^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$')


def read_lines(theme):
    with open(theme.master, encoding='utf-8') as f:
        return f.readlines()


def values(lines):
    out = {}
    for line in lines:
        m = LINE.match(line.rstrip('\n'))
        if m:
            out[m.group(2)] = m.group(4)
    return out


def master_hue(theme, vals):
    return to_oklch(*parse(vals[theme.hue_key])[0])[2]


def set_key(theme, key, value):
    """Change (or add) one key in the master file."""
    lines, found = read_lines(theme), False
    for i, line in enumerate(lines):
        m = LINE.match(line.rstrip('\n'))
        if m and m.group(2) == key:
            ind, k, sep, _, rest = m.groups()
            lines[i] = f'{ind}{k}{sep}{value}{rest}\n'
            found = True
    if not found:
        lines.append(f'{key}: {value};\n')
    with open(theme.master, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f'{key}: {value}' + ('' if found else '  (new key)'))


def build_desktop(theme, name, spec, lines, base_hue):
    """Write desktop/<prefix><name>.tdesktop-theme; return its key -> value dict."""
    shift = 0 if spec.get('hue') is None else spec['hue'] - base_hue
    fixed = dict(spec.get('fixed', {}))
    out, vals = [], {}
    for line in lines:
        m = LINE.match(line.rstrip('\n'))
        if not m:
            out.append(line)
            continue
        ind, key, sep, val, rest = m.groups()
        if key in fixed:
            val = fixed.pop(key)
        elif shift and HEX.match(val) and key not in theme.keep and not key.startswith(theme.keep_prefix):
            val = rotate(val, shift, spec.get('light', 0))
        vals[key] = val
        out.append(f'{ind}{key}{sep}{val}{rest}\n')
    for key, val in fixed.items():
        out.append(f'{key}: {val};\n')
        vals[key] = val
    os.makedirs(theme.path('desktop'), exist_ok=True)
    with open(theme.path('base', 'background.jpg'), 'rb') as f:
        wallpaper = f.read()
    with zipfile.ZipFile(theme.path('desktop', f'{theme.prefix}{name}.tdesktop-theme'), 'w', zipfile.ZIP_DEFLATED) as z:
        # fixed timestamps: the file only changes when its contents do
        for arcname, data in (('background.jpg', wallpaper),
                              ('colors.tdesktop-theme', ''.join(out).encode('utf-8'))):
            info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return vals
