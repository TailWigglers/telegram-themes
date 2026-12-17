"""Color math shared by all themes: OKLCH conversions, hex parsing, hue rotation."""
import math

# ---------------------------------------------------------------- OKLab
def _lin(c):   return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def _gam(c):   return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

def to_oklch(r, g, b):
    r, g, b = _lin(r), _lin(g), _lin(b)
    l = (0.4122214708*r + 0.5363325363*g + 0.0514459929*b) ** (1/3)
    m = (0.2119034982*r + 0.6806995451*g + 0.1073969566*b) ** (1/3)
    s = (0.0883024619*r + 0.2817188376*g + 0.6299787005*b) ** (1/3)
    L = 0.2104542553*l + 0.7936177850*m - 0.0040720468*s
    a = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s
    bb = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360

def from_oklch(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774*a + 0.2158037573*b) ** 3
    m = (L - 0.1055613458*a - 0.0638541728*b) ** 3
    s = (L - 0.0894841775*a - 1.2914855480*b) ** 3
    r = 4.0767416621*l - 3.3077115913*m + 0.2309699292*s
    g = -1.2684380046*l + 2.6097574011*m - 0.3413193965*s
    bl = -0.0041960863*l - 0.7034186147*m + 1.7076147010*s
    return tuple(_gam(x) if x > 0 else 0.0 for x in (r, g, bl)), all(-1e-4 <= x <= 1.0001 for x in (r, g, bl))

def oklch_to_rgb(L, C, H):
    """Map into sRGB by lowering chroma until it fits."""
    rgb, ok = from_oklch(L, C, H)
    if ok:
        return rgb
    lo, hi = 0.0, C
    for _ in range(25):
        mid = (lo + hi) / 2
        rgb_mid, ok = from_oklch(L, mid, H)
        lo, hi = (mid, hi) if ok else (lo, mid)
    return from_oklch(L, lo, H)[0]

# ---------------------------------------------------------------- colors
def parse(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)), h[6:8]

def fmt(rgb, alpha=''):
    return '#' + ''.join('%02x' % max(0, min(255, round(c * 255))) for c in rgb) + alpha

def rotate(value, shift, light):
    rgb, alpha = parse(value)
    L, C, H = to_oklch(*rgb)
    if C < 0.012:                      # grey / black / white: untouched
        return value
    if light and L > 0.45:             # brighten visible accents a bit
        L = min(0.97, L + light * (1 - L) / 0.55)
    return fmt(oklch_to_rgb(L, C, (H + shift) % 360), alpha)

def argb_int(hexval):
    rgb, alpha = parse(hexval)
    a = int(alpha, 16) if alpha else 255
    v = (a << 24) | (round(rgb[0]*255) << 16) | (round(rgb[1]*255) << 8) | round(rgb[2]*255)
    return v - (1 << 32) if v >= 1 << 31 else v

def int_hex(v):
    v &= 0xffffffff
    return '#%06x%02x' % (v & 0xffffff, v >> 24)    # desktop-style #rrggbbaa

def resolve(vals, key, depth=0):
    """Follow Desktop key references (e.g. boxBg: windowBg) down to a hex value."""
    v = vals.get(key, '#ff00ff')
    return v if v.startswith('#') or depth > 10 else resolve(vals, v, depth + 1)

def css(v):
    v = v.lstrip('#')
    if len(v) == 8:
        return 'rgba(%d,%d,%d,%.2f)' % (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), int(v[6:8], 16) / 255)
    return '#' + v
