#!/usr/bin/env python3
"""Build the AMOLED Telegram theme family (Desktop + Android) from one master.

base/colors.tdesktop-theme is the master (red, Desktop format). Every other
variant is made by rotating the hue of its accent colors in OKLCH, which keeps
each color's perceived brightness and saturation. Greys and blacks stay as they
are, and so do the keys listed in KEEP (avatar colors, delete/error reds,
the green "answer call" button...).

Android: base/night.attheme (Telegram Android's built-in Night theme) is the
starting point. Its greys are pushed to AMOLED black and its blue accent is
rotated to each variant's hue; then the keys in ANDROID_MAP are copied from
the matching Desktop variant, so changes to the master reach both platforms.

Output
  desktop/amoled-<color>.tdesktop-theme
  android/amoled-<color>.attheme
  preview.html

Usage
  python3 build_themes.py                  build everything
  python3 build_themes.py get KEY          print a key's value in the master
  python3 build_themes.py set KEY VALUE    change a key in the master, then rebuild all
        e.g. set msgOutBg '#3a0509'   (give accent colors as red shades; they rotate per variant)
  python3 build_themes.py --only blue      build just one variant

Per-variant fixes that should NOT rotate go in VARIANTS[...]['fixed'].
Values there are written as-is into that one variant.
"""
import math, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'base', 'colors.tdesktop-theme')
WALLPAPER = os.path.join(HERE, 'base', 'background.jpg')
ANDROID_BASE = os.path.join(HERE, 'base', 'night.attheme')
DESKTOP_OUT = os.path.join(HERE, 'desktop')
ANDROID_OUT = os.path.join(HERE, 'android')
PREFIX = 'amoled-'

# Android draws outgoing bubbles with one gradient spanning the whole chat
# screen (MessageDrawable.java): chat_outBubbleGradient2 at the top,
# chat_outBubbleGradient in the middle, chat_outBubble at the bottom (newest).
# Values are OKLCH lightness for msgOutBg's hue; msgOutBg itself is ~0.27.
# Set ANDROID_BUBBLE_GRADIENT = False for solid bubbles (msgOutBg).
ANDROID_BUBBLE_GRADIENT = True
ANDROID_BUBBLE_TOP, ANDROID_BUBBLE_MID, ANDROID_BUBBLE_BOTTOM = 0.19, 0.27, 0.37

# hue: OKLCH hue in degrees (None = master hue, no rotation)
# light: pushes bright accents (text, icons, buttons) lighter; hues like
#        yellow/blue look dull at red's lightness.
# fixed: per-variant absolute overrides, applied after rotation.
# bright hues: black text on filled accent surfaces (buttons, unread badges)
DARK_TEXT = {'activeButtonFg': '#000000', 'activeButtonFgOver': '#000000', 'dialogsUnreadFg': '#000000'}

VARIANTS = {
    'red':     dict(hue=None),
    'orange':  dict(hue=52,  light=0.06),
    'gold':    dict(hue=78,  light=0.10),
    'yellow':  dict(hue=95,  light=0.16, fixed=DARK_TEXT),
    'lime':    dict(hue=125, light=0.12, fixed=DARK_TEXT),
    'green':   dict(hue=148, light=0.08),
    'teal':    dict(hue=192, light=0.08),
    'cyan':    dict(hue=222, light=0.10),
    'blue':    dict(hue=255, light=0.10),
    'indigo':  dict(hue=280, light=0.08),
    'purple':  dict(hue=305, light=0.08),
    'magenta': dict(hue=335, light=0.06),
    'pink':    dict(hue=355, light=0.08),
}

# never rotated: meaning-carrying colors and the varied avatar/name palette
KEEP_PREFIX = ('historyPeer', 'mediaviewFile')
KEEP = {
    'titleButtonCloseBgOver', 'attentionButtonFg', 'attentionButtonFgOver',
    'attentionButtonBgOver', 'attentionButtonBgRipple', 'activeLineFgError',
    'boxTextFgError', 'callHangupBg', 'callHangupRipple', 'callAnswerBg',
    'callAnswerRipple', 'callAnswerBgOuter', 'callArrowMissedFg', 'youtubePlayIconBg',
}

LINE = re.compile(r'^(\s*)(\w+)(\s*:\s*)([^;]+?)(\s*;.*)$')
HEX = re.compile(r'^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$')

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

def read_lines():
    with open(BASE, encoding='utf-8') as f:
        return f.readlines()

def values(lines):
    out = {}
    for line in lines:
        m = LINE.match(line.rstrip('\n'))
        if m:
            out[m.group(2)] = m.group(4)
    return out

def master_hue(vals):
    return to_oklch(*parse(vals['windowBgActive'])[0])[2]

def build_variant(name, spec, lines, base_hue):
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
        elif shift and HEX.match(val) and key not in KEEP and not key.startswith(KEEP_PREFIX):
            val = rotate(val, shift, spec.get('light', 0))
        vals[key] = val
        out.append(f'{ind}{key}{sep}{val}{rest}\n')
    for key, val in fixed.items():
        out.append(f'{key}: {val};\n')
        vals[key] = val
    os.makedirs(DESKTOP_OUT, exist_ok=True)
    path = os.path.join(DESKTOP_OUT, f'{PREFIX}{name}.tdesktop-theme')
    with open(WALLPAPER, 'rb') as f:
        wallpaper = f.read()
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        # fixed timestamps: the file only changes when its contents do
        for arcname, data in (('background.jpg', wallpaper),
                              ('colors.tdesktop-theme', ''.join(out).encode('utf-8'))):
            info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return vals

# ---------------------------------------------------------------- Android
# android key -> desktop key (resolved in the built desktop variant) or a literal '#hex'.
# 'key/aa' takes that desktop color with alpha aa (hex), e.g. 'windowBgActive/1a'.
# 'key^0.85' takes that desktop color at OKLCH lightness 0.85 (same hue; chroma scaled along for targets <= 0.6).
ANDROID_MAP = {
    # backgrounds: lists/chats pure black, bars tinted, dialogs + section gaps grey
    'windowBackgroundWhite': '#000000', 'windowBackgroundGray': 'windowBg',
    'chat_wallpaper': '#000000', 'actionBarDefault': 'topBarBg',
    'actionBarDefaultSelector': 'dialogsRippleBg', 'actionBarDefaultSubmenuBackground': 'menuBg',
    'actionBarDefaultSubmenuItem': 'windowFg', 'actionBarDefaultSubtitle': 'windowSubTextFg',
    'actionBarActionModeDefault': 'topBarBg',
    # the folder-tab pill is actionBarTabLine painted at a fixed ~12% opacity
    # (FilterTabsView.java), so it needs a very light color to show on black
    'actionBarTabActiveText': 'windowActiveTextFg', 'actionBarTabLine': 'windowActiveTextFg^0.88',
    'actionBarTabUnactiveText': 'dialogsTextFg', 'actionBarTabSelector': 'dialogsRippleBg',
    'chat_messagePanelBackground': 'historyComposeAreaBg', 'chat_emojiPanelBackground': 'historyComposeAreaBg',
    'chat_topPanelBackground': 'historyComposeAreaBg', 'chat_topPanelLine': 'windowBgActive',
    'chat_topPanelTitle': 'windowActiveTextFg',
    'chats_menuBackground': 'windowBg', 'chats_menuTopBackgroundCats': 'mainMenuCoverBg',
    'chats_menuTopBackground': 'mainMenuCoverBg', 'chats_menuItemText': 'windowFg',
    'chats_menuItemIcon': 'menuIconFg', 'chats_menuName': 'windowFg',
    'dialogBackground': 'boxBg', 'dialogBackgroundGray': 'windowBgOver', 'dialogTextBlack': 'windowFg',
    'dialogButton': 'lightButtonFg', 'dialogTextBlue': 'windowActiveTextFg',
    'divider': 'menuSeparatorFg', 'listSelectorSDK21': 'dialogsRippleBg',
    'windowBackgroundWhiteInputField': '#333333', 'windowBackgroundWhiteInputFieldActivated': 'windowBgActive',
    # chat list
    'chats_name': 'dialogsNameFg', 'chats_message': 'dialogsTextFg', 'chats_date': 'dialogsDateFg',
    'chats_nameMessage': 'windowActiveTextFg', 'chats_actionMessage': 'windowActiveTextFg',
    'chats_sentCheck': 'dialogsSentIconFg', 'chats_sentReadCheck': 'dialogsSentIconFg',
    'chats_draft': 'dialogsDraftFg', 'chats_onlineCircle': 'dialogsOnlineBadgeFg',
    'chats_unreadCounter': 'dialogsUnreadBg', 'chats_unreadCounterMuted': 'dialogsUnreadBgMuted',
    'chats_unreadCounterText': 'dialogsUnreadFg', 'chats_tabletSelectedOverlay': 'dialogsBgActive',
    'chats_actionBackground': 'activeButtonBg', 'chats_actionPressedBackground': 'activeButtonBgOver',
    'chats_actionIcon': 'activeButtonFg', 'chats_muteIcon': 'windowSubTextFg',
    # chats_pinnedOverlay is not mapped: current Telegram Android never draws it
    # (the drawRect calls in DialogCell.java are commented out).
    'chats_pinnedIcon': 'windowActiveTextFg',
    # bubbles
    'chat_inBubble': 'msgInBg', 'chat_inBubbleSelected': 'msgInBgSelected',
    'chat_outBubbleSelected': 'msgOutBgSelected',
    **({'chat_outBubble': f'msgOutBg^{ANDROID_BUBBLE_BOTTOM}',
        'chat_outBubbleGradient': f'msgOutBg^{ANDROID_BUBBLE_MID}',
        'chat_outBubbleGradient2': f'msgOutBg^{ANDROID_BUBBLE_TOP}'}
       if ANDROID_BUBBLE_GRADIENT else
       {'chat_outBubble': 'msgOutBg', 'chat_outBubbleGradient': 'msgOutBg', 'chat_outBubbleGradient2': 'msgOutBg'}),
    'chat_messageTextIn': 'historyTextInFg', 'chat_messageTextOut': 'historyTextOutFg',
    'chat_messageLinkIn': 'historyLinkInFg', 'chat_messageLinkOut': 'historyLinkOutFg',
    'chat_inTimeText': 'msgInDateFg', 'chat_outTimeText': 'msgOutDateFg',
    'chat_inViews': 'msgInDateFg', 'chat_outViews': 'msgOutDateFg',
    'chat_outSentCheck': 'historyOutIconFg', 'chat_outSentCheckRead': 'historyOutIconFg',
    'chat_inReplyLine': 'msgInReplyBarColor', 'chat_outReplyLine': 'msgOutReplyBarColor',
    'chat_inReplyNameText': 'msgInServiceFg', 'chat_outReplyNameText': 'msgOutServiceFg',
    'chat_inForwardedNameText': 'msgInServiceFg', 'chat_outForwardedNameText': 'msgOutServiceFg',
    'chat_inPreviewLine': 'msgInReplyBarColor', 'chat_outPreviewLine': 'msgOutReplyBarColor',
    'chat_inLoader': 'msgFileInBg', 'chat_outLoader': 'msgFileOutBg',
    'chat_inFileBackground': 'msgFileInBg', 'chat_outFileBackground': 'msgFileOutBg',
    'chat_inVoiceSeekbarFill': 'msgWaveformInActive', 'chat_outVoiceSeekbarFill': 'msgWaveformOutActive',
    'chat_inAudioSeekbarFill': 'msgWaveformInActive', 'chat_outAudioSeekbarFill': 'msgWaveformOutActive',
    'chat_selectedBackground': 'msgSelectOverlay',
    'chat_serviceBackground': 'msgServiceBg', 'chat_serviceText': 'msgServiceFg',
    'chat_unreadMessagesStartBackground': 'historyUnreadBarBg',
    'chat_unreadMessagesStartText': 'historyUnreadBarFg',
    'chat_goDownButton': 'historyToDownBg', 'chat_goDownButtonIcon': 'historyToDownFg',
    # compose
    'chat_messagePanelText': 'windowFg', 'chat_messagePanelHint': 'placeholderFg',
    'chat_messagePanelIcons': 'historyComposeIconFg', 'chat_messagePanelSend': 'historySendIconFg',
    'chat_messagePanelVoiceBackground': 'windowBgActive', 'chat_recordedVoiceBackground': 'windowBgActive',
    # generic text + controls
    'windowBackgroundWhiteBlackText': 'windowFg', 'windowBackgroundWhiteGrayText': 'windowSubTextFg',
    'windowBackgroundWhiteGrayText2': 'windowSubTextFg', 'windowBackgroundWhiteBlueHeader': 'windowActiveTextFg',
    'windowBackgroundWhiteBlueText': 'windowActiveTextFg', 'windowBackgroundWhiteLinkText': 'historyLinkInFg',
    'featuredStickers_addButton': 'activeButtonBg', 'featuredStickers_buttonText': 'activeButtonFg',
    'checkboxSquareBackground': 'windowBgActive', 'switchTrack': 'sliderBgInactive',
    'switchTrackChecked': 'windowBgActive', 'radioBackgroundChecked': 'windowBgActive',
    'player_progress': 'mediaPlayerActiveFg',
}
# semantic colors Android keeps as they are (names carry the meaning)
ANDROID_KEEP = re.compile(r'avatar_(background2?|backgroundInProfile|nameInMessage)(Red|Orange|Violet|Green|Cyan|Blue|Pink)|Red|Green|Orange|Violet|Cyan|Pink|Yellow|chat_attach(?!ActiveTab|UnactiveTab)|premium|Gift')

def argb_int(hexval):
    rgb, alpha = parse(hexval)
    a = int(alpha, 16) if alpha else 255
    v = (a << 24) | (round(rgb[0]*255) << 16) | (round(rgb[1]*255) << 8) | round(rgb[2]*255)
    return v - (1 << 32) if v >= 1 << 31 else v

def int_hex(v):
    v &= 0xffffffff
    return '#%06x%02x' % (v & 0xffffff, v >> 24)    # desktop-style #rrggbbaa

def android_generic(hexval, target_hue, light):
    """Night theme color -> AMOLED: greys pushed down, blue accent rotated."""
    rgb, alpha = parse(hexval)
    L, C, H = to_oklch(*rgb)
    if C < 0.02:
        L = max(0.0, (L - 0.2) * 1.25) if L < 0.6 else 0.5 + (L - 0.6) * 1.25
        return fmt(oklch_to_rgb(L, 0, 0), alpha)
    if light and L > 0.45:
        L = min(0.97, L + light * (1 - L) / 0.55)
    return fmt(oklch_to_rgb(L, C, target_hue), alpha)

def build_android(name, spec, dvals, target_hue):
    pairs = []
    with open(ANDROID_BASE, encoding='utf-8') as f:
        for line in f:
            if '=' in line:
                k, v = line.strip().split('=', 1)
                if v.startswith('#'):          # #AARRGGBB or #RRGGBB
                    n = int(v[1:], 16) | (0 if len(v) == 9 else 0xff000000)
                    v = n - (1 << 32) if n >= 1 << 31 else n
                pairs.append([k, int(v)])
    keys = {k for k, _ in pairs}
    for p in pairs:
        if p[0] not in ANDROID_MAP and not ANDROID_KEEP.search(p[0]):
            p[1] = argb_int(android_generic(int_hex(p[1]), target_hue, spec.get('light', 0)))
    def src_color(src):
        if src.startswith('#'):
            return src
        if '^' in src:
            key, light = src.split('^')
            rgb, alpha = parse(resolve(dvals, key))
            L, C, H = to_oklch(*rgb)
            # dark targets (bubbles): scale chroma with lightness so they stay as vivid
            if float(light) <= 0.6:
                C *= float(light) / max(L, 1e-6)
            return fmt(oklch_to_rgb(float(light), C, H), alpha)
        key, _, alpha = src.partition('/')
        color = resolve(dvals, key)
        return color[:7] + alpha if alpha else color
    mapped = {k: src_color(src) for k, src in ANDROID_MAP.items()}
    for p in pairs:
        if p[0] in mapped:
            p[1] = argb_int(mapped[p[0]])
    pairs += [[k, argb_int(v)] for k, v in mapped.items() if k not in keys]
    os.makedirs(ANDROID_OUT, exist_ok=True)
    with open(os.path.join(ANDROID_OUT, f'{PREFIX}{name}.attheme'), 'w', encoding='utf-8') as f:
        f.writelines(f'{k}={v}\n' for k, v in pairs)
    return {k: int_hex(v) for k, v in pairs}

# ---------------------------------------------------------------- preview
def resolve(vals, key, depth=0):
    v = vals.get(key, '#ff00ff')
    return v if v.startswith('#') or depth > 10 else resolve(vals, v, depth + 1)

def css(v):
    v = v.lstrip('#')
    if len(v) == 8:
        return 'rgba(%d,%d,%d,%.2f)' % (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), int(v[6:8], 16) / 255)
    return '#' + v

def preview_section(name, vals, avals=None):
    C = lambda k: css(resolve(vals, k))
    chats = [('Dante', 'lol that ending was insane', '22:41', 3, False, 1),
             ('Nightshift crew', 'Mara: who has the keys?', '22:17', 12, False, 4),
             ('Vex', 'sent you the files', '21:58', 0, True, 6),
             ('Dev Updates', 'New release is out', 'Mon', 48, True, 2),
             ('Lena', 'ok see you tomorrow', 'Sun', 0, False, 5)]
    rows = ''
    for i, (n, t, d, u, muted, p) in enumerate(chats):
        act = i == 0
        bg = C('dialogsBgActive') if act else C('dialogsBg')
        badge = ''
        if u:
            bb = C('dialogsUnreadBgActive') if act else C('dialogsUnreadBgMuted') if muted else C('dialogsUnreadBg')
            bf = C('dialogsUnreadFgActive') if act else C('dialogsUnreadFg')
            badge = f'<span class="badge" style="background:{bb};color:{bf}">{u}</span>'
        rows += (f'<div class="row" style="background:{bg}"><div class="av" style="background:{C(f"historyPeer{p}UserpicBg")}">{n[0]}</div>'
                 f'<div class="meta"><div class="l1"><b style="color:{C("dialogsNameFgActive") if act else C("dialogsNameFg")}">{n}</b>'
                 f'<span style="color:{C("dialogsDateFgActive") if act else C("dialogsDateFg")}">{d}</span></div>'
                 f'<div class="l2"><span style="color:{C("dialogsTextFgActive") if act else C("dialogsTextFg")}">{t}</span>{badge}</div></div></div>')
    folders = ''.join(
        f'<div class="fold" style="background:{C("sideBarBgActive") if i == 0 else "transparent"};color:{C("sideBarTextFgActive") if i == 0 else C("sideBarTextFg")}">'
        f'<div style="font-size:18px;color:{C("sideBarIconFgActive") if i == 0 else C("sideBarIconFg")}">{ic}</div>{nm}</div>'
        for i, (ic, nm) in enumerate([('☰', 'All chats'), ('●', 'Personal'), ('◆', 'Work')]))
    def msg(side, txt, time, reply=None):
        o = side == 'out'
        rp = ''
        if reply:
            rp = (f'<div class="reply" style="border-color:{C("msgOutReplyBarColor" if o else "msgInReplyBarColor")}">'
                  f'<b style="color:{C("msgOutServiceFg" if o else "msgInServiceFg")}">{reply}</b></div>')
        tick = f' <span style="color:{C("historyOutIconFg")}">✓✓</span>' if o else ''
        return (f'<div class="msg {side}" style="background:{C("msgOutBg" if o else "msgInBg")};color:{C("historyTextOutFg" if o else "historyTextInFg")}">'
                f'{rp}{txt}<span class="tm" style="color:{C("msgOutDateFg" if o else "msgInDateFg")}">{time}{tick}</span></div>')
    link = lambda k, t: f'<span style="color:{C(k)};text-decoration:underline">{t}</span>'
    msgs = (msg('in', 'yo did you finish it?', '22:30') + msg('out', 'just now. the boss fight was unreal', '22:34')
            + msg('in', 'clip: ' + link('historyLinkInFg', 'github.com/dante/cutscene'), '22:38')
            + msg('out', 'wait till you see ' + link('historyLinkOutFg', 'youtu.be/x9ks2'), '22:41', reply='Dante')
            + f'<div class="unread" style="background:{C("historyUnreadBarBg")};color:{C("historyUnreadBarFg")}">Unread messages</div>'
            + msg('in', 'watching it rn', '22:42'))
    return f'''<section><h2>{name}</h2>
<div class="app" style="color:{C("windowFg")}">
 <div class="title" style="background:{C("titleBg")}"></div>
 <div class="body">
  <div class="side" style="background:{C("sideBarBg")}">{folders}</div>
  <div class="list" style="background:{C("dialogsBg")}"><div class="search" style="background:{C("filterInputInactiveBg")};color:{C("placeholderFg")}">Search</div>{rows}</div>
  <div class="chat"><div class="top" style="background:{C("topBarBg")}"><b>Dante</b><div style="color:{C("windowActiveTextFg")};font-size:12px">online</div></div>
   <div class="hist" style="background:#000">{msgs}</div>
   <div class="compose" style="background:{C("historyComposeAreaBg")}"><span style="flex:1;color:{C("placeholderFg")}">Write a message…</span><span style="color:{C("historySendIconFg")};font-size:20px">➤</span></div>
  </div>
  <div class="box" style="background:{C("boxBg")}"><div style="color:{C("windowActiveTextFg")};font-weight:600">Settings</div>
   <div style="margin:10px 0 4px">Night mode <span class="tog" style="background:{C("windowBgActive")}"></span></div>
   <div class="slider" style="background:{C("sliderBgInactive")}"><i style="background:{C("sliderBgActive")}"></i></div>
   <button style="background:{C("activeButtonBg")};color:{C("activeButtonFg")}">Save</button>
   <button style="background:transparent;color:{C("lightButtonFg")}">Cancel</button>
   <div style="color:{C("attentionButtonFg")};margin-top:8px">Delete chat</div></div>
 </div></div>{android_mock(avals) if avals else ''}</section>'''

# Android's own avatar colors (the theme leaves them alone); preview only
AVATAR = {'Red': '#ff516a', 'Blue': '#5caffa', 'Violet': '#b694f9', 'Green': '#9ad164'}

def android_mock(av):
    A = lambda k: css(av.get(k, '#ff00ffff'))
    rows = ''.join(
        f'<div class="arow"><div class="av" style="background:{AVATAR[c]}">{n[0]}</div>'
        f'<div class="meta"><div class="l1"><b style="color:{A("chats_name")}">{n}</b><span style="color:{A("chats_date")}">{d}</span></div>'
        f'<div class="l2"><span style="color:{A("chats_message")}">{t}</span>'
        + (f'<span class="badge" style="background:{A("chats_unreadCounter")};color:{A("chats_unreadCounterText")}">{u}</span>' if u else '')
        + '</div></div></div>'
        for n, t, d, u, c in [('Dante', 'lol that ending', '22:41', 3, 'Red'), ('Nightshift', 'Mara: keys?', '22:17', 12, 'Blue'),
                              ('Vex', 'sent the files', '21:58', 0, 'Violet'), ('Lena', 'see you tomorrow', 'Sun', 0, 'Green')])
    stops = [parse(av.get(k, '#ff00ffff'))[0] for k in ('chat_outBubbleGradient2', 'chat_outBubbleGradient', 'chat_outBubble')]
    def screen_gradient(f):           # f: 0 = top of chat, 1 = bottom
        a, b, t = (stops[0], stops[1], f * 2) if f < 0.5 else (stops[1], stops[2], f * 2 - 1)
        return css(fmt([x + (y - x) * t for x, y in zip(a, b)]))
    def bub(o, t, f=1.0):
        bg = screen_gradient(f) if o else A('chat_inBubble')
        fg = A('chat_messageTextOut' if o else 'chat_messageTextIn')
        return f'<div class="msg {"out" if o else "in"}" style="background:{bg};color:{fg}">{t}</div>'
    return f'''<div class="phones">
 <div class="phone" style="background:{A("windowBackgroundWhite")}">
  <div class="abar" style="background:{A("actionBarDefault")};color:{A("actionBarDefaultTitle")}">☰ Telegram</div>
  <div class="tabs" style="background:{A("actionBarDefault")}"><span style="color:{A("actionBarTabActiveText")};border-bottom:2px solid {A("actionBarTabLine")}">All</span><span style="color:{A("actionBarTabUnactiveText")}">Personal</span></div>
  {rows}<div class="fab" style="background:{A("chats_actionBackground")};color:{A("chats_actionIcon")}">✎</div></div>
 <div class="phone" style="background:{A("chat_wallpaper")}">
  <div class="abar" style="background:{A("actionBarDefault")};color:{A("actionBarDefaultTitle")}">← Dante</div>
  <div class="hist" style="justify-content:space-between">{bub(1, 'yo', 0.05)}{bub(0, 'did you finish it?')}{bub(1, 'yesterday, yeah', 0.3)}{bub(0, 'and?')}{bub(1, 'just now, unreal', 0.55)}{bub(1, 'check this <u style="color:' + A("chat_messageLinkOut") + '">youtu.be/x9</u>', 0.75)}{bub(0, 'watching rn')}{bub(1, 'newest message', 0.97)}</div>
  <div class="compose" style="background:{A("chat_messagePanelBackground")};color:{A("chat_messagePanelHint")}">Message<span style="margin-left:auto;color:{A("chat_messagePanelSend")}">➤</span></div></div>
</div>'''

STYLE = '''body{background:#2a2a2a;font:14px/1.35 system-ui,sans-serif;color:#ddd;margin:20px}
section{margin-bottom:22px}h2{font-size:15px;margin:0 0 6px;color:#fff;text-transform:capitalize}
.app{max-width:1100px;border-radius:8px;overflow:hidden;border:1px solid #444}.title{height:14px}
.body{display:flex;height:330px}.side{width:62px;padding-top:6px}.fold{text-align:center;font-size:10px;padding:7px 0}
.list{width:260px}.search{margin:8px;border-radius:16px;padding:5px 12px}
.row{display:flex;gap:9px;padding:6px 9px;align-items:center}.av{width:38px;height:38px;border-radius:50%;flex:none;display:grid;place-items:center;color:#fff;font-weight:600}
.meta{flex:1;min-width:0}.l1,.l2{display:flex;justify-content:space-between;gap:6px;font-size:13px}.l2 span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.badge{border-radius:10px;padding:0 6px;font-size:11px;font-weight:600;line-height:18px}
.chat{flex:1;display:flex;flex-direction:column}.top{padding:7px 14px}.hist{flex:1;padding:8px 14px;display:flex;flex-direction:column;gap:5px;overflow:hidden}
.msg{max-width:65%;padding:5px 10px;border-radius:12px}.msg.in{align-self:flex-start}.msg.out{align-self:flex-end}
.tm{font-size:11px;float:right;margin:5px 0 -3px 10px}.reply{border-left:3px solid;padding-left:7px;font-size:12px}
.unread{text-align:center;font-size:12px;padding:2px;margin:0 -14px}.compose{display:flex;padding:10px 14px}
.box{width:190px;padding:12px;font-size:13px}.box button{border:0;border-radius:6px;padding:6px 12px;font-weight:600;margin-top:10px}
.tog{display:inline-block;width:26px;height:12px;border-radius:6px;vertical-align:middle;margin-left:6px}
.slider{height:3px;border-radius:2px}.slider i{display:block;width:60%;height:3px;border-radius:2px}
section{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-start}section h2{width:100%}.app{flex:1 1 700px}
.phones{display:flex;gap:10px}.phone{width:190px;height:352px;border-radius:14px;border:1px solid #444;overflow:hidden;display:flex;flex-direction:column;position:relative;font-size:12px}
.abar{padding:10px 12px;font-weight:600}.tabs{display:flex;gap:14px;padding:0 12px}.tabs span{padding:3px 0 5px}
.arow{display:flex;gap:8px;padding:6px 10px;align-items:center}.arow .av{width:34px;height:34px}.arow .l1,.arow .l2{font-size:12px}
.fab{position:absolute;right:12px;bottom:12px;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;font-size:18px}
.phone .hist{padding:8px}.phone .msg{max-width:80%;font-size:12px}.phone .compose{padding:9px 12px}'''

def write_preview(all_vals, android_vals=None):
    android_vals = android_vals or {}
    body = ''.join(preview_section(n, v, android_vals.get(n)) for n, v in all_vals.items())
    with open(os.path.join(HERE, 'preview.html'), 'w', encoding='utf-8') as f:
        f.write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>AMOLED theme family</title>'
                f'<style>{STYLE}</style></head><body>{body}</body></html>')

# ---------------------------------------------------------------- CLI
def set_key(key, value):
    lines, found = read_lines(), False
    for i, line in enumerate(lines):
        m = LINE.match(line.rstrip('\n'))
        if m and m.group(2) == key:
            ind, k, sep, _, rest = m.groups()
            lines[i] = f'{ind}{k}{sep}{value}{rest}\n'
            found = True
    if not found:
        lines.append(f'{key}: {value};\n')
    with open(BASE, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f'{key}: {value}' + ('' if found else '  (new key)'))

def main(argv):
    if argv[:1] == ['get']:
        print(values(read_lines()).get(argv[1], '(not set)'))
        return
    if argv[:1] == ['set']:
        set_key(argv[1], argv[2])
        argv = argv[3:]
    only = argv[argv.index('--only') + 1] if '--only' in argv else None
    lines = read_lines()
    base_hue = master_hue(values(lines))
    built, android = {}, {}
    for name, spec in VARIANTS.items():
        if only and name != only:
            continue
        built[name] = build_variant(name, spec, lines, base_hue)
        hue = base_hue if spec.get('hue') is None else spec['hue']
        android[name] = build_android(name, spec, built[name], hue)
        print(f'built desktop/{PREFIX}{name}.tdesktop-theme + android/{PREFIX}{name}.attheme')
    if not only:
        write_preview(built, android)
        print('wrote preview.html')

if __name__ == '__main__':
    main(sys.argv[1:])
