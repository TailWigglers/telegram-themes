"""preview.html: Telegram's own theme preview screens, drawn with each variant's colors."""
import os

from .color import css, fmt, parse, resolve

def svg(paths, size=18, color='currentColor', fill=False, sw=2, style=''):
    mode = 'fill="currentColor" stroke="none"' if fill else f'fill="none" stroke="currentColor" stroke-width="{sw}"'
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" {mode} stroke-linecap="round" '
            f'stroke-linejoin="round" style="color:{color};flex:none;{style}">{paths}</svg>')

ICON = {
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'search': '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    'phone': '<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'dots': '<circle cx="12" cy="5" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="12" cy="19" r="2"/>',
    'pin': '<path d="M9 3h6l-1 6 3 3H7l3-3zM12 12v8"/>',
    'clip': '<path d="M21 11l-8.5 8.5a5 5 0 0 1-7-7L14 4a3.5 3.5 0 0 1 5 5l-8.5 8.5a2 2 0 0 1-3-3L15 7"/>',
    'smile': '<circle cx="12" cy="12" r="9"/><path d="M8.5 14a4 4 0 0 0 7 0M9 9.5h.01M15 9.5h.01"/>',
    'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    'checks': '<path d="M2 13l4 4 8-9M10 15l2 2 8-9"/>',
    'group': ('<circle cx="9" cy="8" r="3.2"/><circle cx="16.5" cy="9" r="2.5"/>'
              '<path d="M3 18c0-3 3-5 6-5s6 2 6 5zM15.5 18c0-1.6-.5-3-1.5-4 .6-.3 1.3-.5 2-.5 2.5 0 4.5 1.7 4.5 4.5z"/>'),
    'pencil': '<path d="M4 20l1-4.5L15.5 5a2 2 0 0 1 3 0l.5.5a2 2 0 0 1 0 3L8.5 19z"/>',
    'back': '<path d="M20 12H5M11 6l-6 6 6 6"/>',
    'lock': '<path d="M6 10h12a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-8a1 1 0 0 1 1-1zM8.5 10V7.5a3.5 3.5 0 0 1 7 0V10h-2V7.5a1.5 1.5 0 0 0-3 0V10z"/>',
    'play': '<path d="M8 5v14l11-7z"/>',
    'pause': '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>',
    'down': '<path d="M12 5v13M6 12l6 6 6-6"/>',
    'mute': '<path d="M4 9h4l5-4v14l-5-4H4zM17 9l5 6M22 9l-5 6"/>',
    'badge': ('<path d="M12 2l2.4 2.2 3.2-.4.7 3.2 2.8 1.6-1.4 2.9 1.4 2.9-2.8 1.6-.7 3.2-3.2-.4L12 21.5'
              'l-2.4-2.2-3.2.4-.7-3.2-2.8-1.6 1.4-2.9-1.4-2.9 2.8-1.6.7-3.2 3.2.4z"/>'),
}

def verified(bg, fg, size=16):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" style="flex:none">'
            f'<g fill="{bg}">{ICON["badge"]}</g><path d="M8 12.2l2.6 2.6L16 9.5" fill="none" stroke="{fg}" '
            f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# Telegram's avatar gradients (top -> bottom), the same palette on both platforms
PEER = {'red': ('#ff845e', '#d45246'), 'orange': ('#febb5b', '#f68136'), 'violet': ('#b694f9', '#6c61df'),
        'green': ('#9ad164', '#46ba43'), 'cyan': ('#5bcbe3', '#359ad4'), 'blue': ('#5caffa', '#408acf'),
        'pink': ('#ff8aac', '#d95574')}

def avatar(text, peer, size):
    top, bottom = PEER[peer]
    return (f'<div class="av" style="width:{size}px;height:{size}px;font-size:{size * 0.4:.0f}px;'
            f'background:linear-gradient({top},{bottom})">{text}</div>')

PHOTO = ('<div class="photo"><i style="background:#d9302c"></i><i style="background:#f2c230"></i><i style="background:#2f62c9"></i>'
         '<i style="background:#e8742a"></i><i style="background:#3f9f4a"></i><i style="background:#f4e04d"></i>'
         '<i style="background:#c23b6a"></i><i style="background:#4a8fe0"></i><b></b></div>')

def waveform(n, active, on, off, height=18):
    bars = ''.join(f'<i style="height:{3 + (j * 7 + (j * j) % 5) % (height - 3)}px;background:{on if j < active else off}"></i>'
                   for j in range(n))
    return f'<div class="wave" style="height:{height}px">{bars}</div>'

# ---- Desktop: Telegram Desktop's theme preview (chat list + "Eva Summer" chat)
def desktop_preview(v, chat_bg='#000'):
    C = lambda k: css(resolve(v, k))
    H = lambda k: resolve(v, k)[:7]
    ticks = lambda c: svg(ICON['checks'], 15, c, sw=1.8)
    rows = [
        ('Eva Summer', 'red', None, 'We are too smart for this world. 🤣😂', '11:00', None, 'pin', True),
        ('Alexandra Smith', 'red', None, 'This is amazing!', '10:00', ('2', False), None, False),
        ('Mike Apple', 'violet', None, '😄 <s>Sticker</s>', '9:00', ('2', True), None, False),
        ('Evening Club', 'orange', 'group', '<s>Eva:</s> <s>Photo</s>', '8:00', None, None, False),
        ('Old Pirates', 'pink', 'group', '<s>Max:</s> Yo-ho-ho!', '7:00', None, None, False),
        ('Max Bright', 'green', None, 'How about some coffee?', '6:00', None, 'read', False),
        ('Natalie Parker', 'cyan', None, 'OK, great)', '5:00', None, 'read', False),
        ('Davy Jones', 'blue', None, '<s>Keynote.pdf</s>', '4:00', None, None, False),
    ]
    out = ''
    for name, peer, icon, text, time, badge, mark, act in rows:
        sfx = 'Active' if act else ''
        service = C('dialogsTextFgService' + sfx)
        text = text.replace('<s>', f'<span style="color:{service}">').replace('</s>', '</span>')
        right = ''
        if badge:
            bb = C('dialogsUnreadBgMuted' if badge[1] else 'dialogsUnreadBg')
            right = f'<span class="cnt" style="background:{bb};color:{C("dialogsUnreadFg")}">{badge[0]}</span>'
        if mark == 'pin':
            right = svg(ICON['pin'], 15, C('dialogsUnreadBgMuted' + sfx), fill=True, style='transform:rotate(45deg)')
        tick = ticks(C('dialogsSentIconFg')) if mark == 'read' else ''
        ic = svg(ICON['group'], 15, C('dialogsChatIconFg' + sfx), fill=True) if icon else ''
        out += (f'<div class="drow" style="background:{C("dialogsBgActive" if act else "dialogsBg")}">{avatar(name[0], peer, 42)}'
                f'<div class="dmeta"><div class="dl1"><b style="color:{C("dialogsNameFg" + sfx)}">{ic}{name}</b>'
                f'<span style="color:{C("dialogsDateFg" + sfx)}">{tick}{time}</span></div>'
                f'<div class="dl2"><span style="color:{C("dialogsTextFg" + sfx)}">{text}</span>{right}</div></div></div>')
    def bin_(body, time, photo=False):
        stamp = f'<span class="dt" style="color:{C("msgInDateFg")}">{time}</span>'
        if photo:
            return (f'<div class="dm in pb" style="background:{C("msgInBg")};color:{C("historyTextInFg")}">'
                    f'{PHOTO}<div class="cap">{body}{stamp}</div></div>')
        return (f'<div class="dm in" style="background:{C("msgInBg")};color:{C("historyTextInFg")}">{body}{stamp}</div>')
    def bout(body, time, extra=''):
        return (f'<div class="dm out" style="background:{C("msgOutBg")};color:{C("historyTextOutFg")}{extra}">{body}'
                f'<span class="dt" style="color:{C("msgOutDateFg")}">{time} {ticks(C("historyOutIconFg"))}</span></div>')
    voice = (f'<div class="voice"><div class="pl" style="background:{C("msgFileOutBg")}">{svg(ICON["play"], 18, C("historyFileOutIconFg"), fill=True)}</div>'
             f'<div>{waveform(34, 13, C("msgWaveformOutActive"), C("msgWaveformOutInactive"))}'
             f'<div style="color:{C("msgOutDateFg")};font-size:11px">0:07</div></div></div>')
    reply = (f'<div class="rep" style="border-color:{C("msgInReplyBarColor")};background:{css(H("msgInReplyBarColor") + "1a")}">'
             f'<b style="color:{C("msgInServiceFg")}">Alex Cassio</b><div>Mark Twain said that ☝️</div></div>')
    hist = (bin_('To reach a port, we must sail. 🤓', '7:00', photo=True)
            + bout(voice, '8:00')
            + f'<div class="svc" style="background:{C("msgServiceBg")};color:{C("msgServiceFg")}">December 26</div>'
            + bout('Twenty years from now you will be more disappointed by the things that you didn\'t do than by the ones you did do. 🧐', '10:00')
            + bout('Mark Twain said that ☝️', '10:00')
            + bin_(reply + 'We are too smart for this world. 🤣😂', '11:00'))
    icon = lambda n, k: svg(ICON[n], 19, C(k), fill=(n == 'dots'))
    return f'''<div class="desk" style="color:{C("windowFg")}">
 <div class="dleft" style="background:{C("dialogsBg")}">
  <div class="dhead">{icon("menu", "dialogsMenuIconFg")}<div class="dsearch" style="background:{C("filterInputInactiveBg")};color:{C("placeholderFg")}">Search</div></div>
  {out}</div>
 <div class="dright">
  <div class="dtop" style="background:{C("topBarBg")}"><div><b style="color:{C("dialogsNameFg")}">Eva Summer</b>
   <div style="color:{C("windowActiveTextFg")};font-size:12px">online</div></div>
   <div class="ticons">{icon("search", "menuIconFg")}{icon("phone", "menuIconFg")}{icon("dots", "menuIconFg")}</div></div>
  <div class="dhist" style="background:{chat_bg}">{hist}</div>
  <div class="dcomp" style="background:{C("historyComposeAreaBg")}">{icon("clip", "historyComposeIconFg")}
   <span style="flex:1;color:{C("placeholderFg")}">Write a message…</span>{icon("smile", "historyComposeIconFg")}{icon("mic", "historyComposeIconFg")}</div>
 </div></div>'''

# ---- Android: Telegram Android's theme preview (chat page + "Theme Preview" chat list)
def android_preview(title, av):
    def A(k, fallback=None):
        val = av.get(k) or (av.get(fallback) if fallback else None) or '#ff00ffff'
        return css(val)
    stops = [parse(av.get(k, '#ff00ffff'))[0] for k in ('chat_outBubbleGradient2', 'chat_outBubbleGradient', 'chat_outBubble')]
    def screen(f):          # outgoing bubbles: one gradient across the screen, f = 0 top .. 1 bottom
        a, b, t = (stops[0], stops[1], f * 2) if f < 0.5 else (stops[1], stops[2], f * 2 - 1)
        return css(fmt([x + (y - x) * t for x, y in zip(a, b)]))
    ticks = lambda c: svg(ICON['checks'], 14, c, sw=1.8)
    def bin_(body, time, photo=False):
        stamp = f'<span class="at" style="color:{A("chat_inTimeText")}">{time}</span>'
        if photo:
            return (f'<div class="am in pb" style="background:{A("chat_inBubble")};color:{A("chat_messageTextIn")}">'
                    f'{PHOTO}<div class="cap">{body}{stamp}</div></div>')
        return (f'<div class="am in" style="background:{A("chat_inBubble")};color:{A("chat_messageTextIn")}">{body}{stamp}</div>')
    def bout(body, time, f):
        return (f'<div class="am out" style="background:{screen(f)};color:{A("chat_messageTextOut")}">{body}'
                f'<span class="at" style="color:{A("chat_outTimeText")}">{time} {ticks(A("chat_outSentCheckRead"))}</span></div>')
    voice = (f'<div class="voice"><div class="pl" style="background:{A("chat_outLoader")}">{svg(ICON["pause"], 16, A("chat_outBubble"), fill=True)}</div>'
             f'<div>{waveform(30, 11, A("chat_outVoiceSeekbarFill"), A("chat_outVoiceSeekbar"), 16)}'
             f'<div style="color:{A("chat_outAudioDurationText", "chat_outTimeText")};font-size:11px">00:03</div></div></div>')
    reply = (f'<div class="rep" style="border-color:{A("chat_inReplyLine")};background:{css(av.get("chat_inReplyLine", "#ffffffff")[:7] + "1a")}">'
             f'<b style="color:{A("chat_inReplyNameText")}">Lucio</b><div class="ell" style="color:{A("chat_inReplyMessageText")}">'
             f'Reinhardt, we need to find you some new tunes 🎶.</div></div>')
    music = (f'<div class="voice"><div class="cover">{svg(ICON["play"], 16, "#fff", fill=True)}'
             f'<span class="dl" style="background:{A("chat_inLoader")}">{svg(ICON["down"], 9, "#fff", sw=3)}</span></div>'
             f'<div><b style="color:{A("chat_inAudioTitleText")}">True Survivor</b>'
             f'<div style="color:{A("chat_inAudioPerformerText", "chat_inTimeText")}">David Hasselhoff</div>'
             f'<div style="color:{A("chat_inAudioDurationText")};font-size:11px">0:00 / 4:03</div></div></div>')
    chat = (bin_('Bring it on! I LIVE for this!', '06:40', photo=True)
            + bout('Reinhardt, we need to find you some new tunes 🎶.', '06:41', 0.45)
            + bout(voice, '06:42', 0.58)
            + bin_(reply + 'Ah, you kids today with techno music! You should enjoy the classics, like Hasselhoff!', '06:41')
            + bin_(music, '06:42')
            + bout('I can\'t even take you seriously right now.', '06:56', 0.95))
    bottom = (f'<div class="abot" style="background:{A("windowBackgroundWhite")};color:{A("dialogButton")}">'
              f'<span>Cancel</span><span style="color:{A("chats_muteIcon")}">● ●</span><span>Apply</span></div>')
    head = lambda left, title, sub, right: (
        f'<div class="ahead" style="background:{A("actionBarDefault")};color:{A("actionBarDefaultIcon")}">{left}'
        f'<div style="flex:1"><div style="color:{A("actionBarDefaultTitle")};font-weight:600;font-size:16px">{title}</div>'
        + (f'<div style="color:{A("actionBarDefaultSubtitle")};font-size:12px">{sub}</div>' if sub else '') + f'</div>{right}</div>')
    rows = [
        ('Eva Summer', 'EV', 'red', '', 'Reminds me of a Chinese proverb…', '07:40', None, 'pin', ''),
        ('Your inner Competition', 'YO', 'orange', '', 'hey, I\'ve updated the source code.', '06:40', ('2', False), None, ''),
        ('Mike Apple', 'MI', 'violet', 'mute', '🤷 <s>Sticker</s>', '05:40', ('3', True), None, ''),
        ('Paul Newman', 'PA', 'green', 'lock', 'Any ideas?', '04:40', None, None, ''),
        ('Old Pirates', 'OL', 'cyan', '', 'Yo-ho-ho!', '03:40', None, 'read', 'You'),
        ('Kate Bright', 'KA', 'blue', '', 'Hola!', '02:40', None, None, ''),
        ('Nick K', 'NI', 'pink', 'verified', 'These are not the droids you are looking for.', '01:40', None, None, ''),
        ('Adler Toberg', 'AD', 'red', 'verified', 'Did someone say peanut butter?', '00:40', None, None, ''),
    ]
    lst = ''
    for nm, ini, peer, flag, text, time, badge, mark, sender in rows:
        text = text.replace('<s>', f'<span style="color:{A("chats_actionMessage")}">').replace('</s>', '</span>')
        name_color = A('chats_secretName') if flag == 'lock' else A('chats_name')
        pre = svg(ICON['lock'], 14, A('chats_secretIcon'), fill=True) if flag == 'lock' else ''
        post = {'mute': svg(ICON['mute'], 14, A('chats_muteIcon'), sw=1.8),
                'verified': verified(A('chats_verifiedBackground'), A('chats_verifiedCheck', 'windowBackgroundWhite'))}.get(flag, '')
        time_html = f'<span style="color:{A("chats_unreadCounter") if badge and not badge[1] else A("chats_date")}">{time}</span>'
        if mark == 'pin':
            time_html = (f'<span class="pinchip" style="background:{css(av.get("chats_pinnedIcon", "#ffffffff")[:7] + "1f")}">'
                         f'{svg(ICON["pin"], 12, A("chats_pinnedIcon"), fill=True, style="transform:rotate(45deg)")}{time_html}</span>')
        if mark in ('pin', 'read'):
            time_html = ticks(A('chats_sentReadCheck')) + time_html
        cnt = ''
        if badge:
            cnt = (f'<span class="cnt" style="background:{A("chats_unreadCounterMuted" if badge[1] else "chats_unreadCounter")};'
                   f'color:{A("chats_unreadCounterText")}">{badge[0]}</span>')
        snd = f'<div style="color:{A("chats_nameMessage")};font-weight:600">{sender}</div>' if sender else ''
        lst += (f'<div class="arow">{avatar(ini, peer, 46)}<div class="ameta" style="border-color:{A("divider")}">'
                f'<div class="al1"><b style="color:{name_color}">{pre}{nm}{post}</b><span class="ar">{time_html}</span></div>'
                f'{snd}<div class="al2"><span style="color:{A("chats_message")}">{text}</span>{cnt}</div></div></div>')
    return f'''<div class="phone" style="background:{A("chat_wallpaper")}">
  {head(svg(ICON["back"], 20, A("actionBarDefaultIcon")), title, "last seen at 06:40", "")}
  <div class="ahist">{chat}</div>{bottom}</div>
 <div class="phone" style="background:{A("windowBackgroundWhite")}">
  {head(svg(ICON["menu"], 20, A("actionBarDefaultIcon")), "Theme Preview", "", svg(ICON["search"], 20, A("actionBarDefaultIcon")))}
  <div class="alist">{lst}</div>
  <div class="fab" style="background:{A("chats_actionBackground")}">{svg(ICON["pencil"], 20, A("chats_actionIcon"), fill=True)}</div>{bottom}</div>'''

def preview_section(theme, name, vals, avals=None):
    phones = android_preview(theme.prefix + name, avals) if avals else ''
    return (f'<section id="{name}"><h2>{name}</h2><div class="shots">'
            f'{desktop_preview(vals, theme.preview_chat_bg)}{phones}</div></section>')

STYLE = '''body{background:#262626;font:14px/1.35 "Open Sans",Roboto,system-ui,sans-serif;color:#ddd;margin:24px}
section{margin-bottom:34px}h2{font-size:16px;margin:0 0 10px;color:#fff;text-transform:capitalize}
.shots{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-start}
svg{display:inline-block;vertical-align:middle}
.av{border-radius:50%;flex:none;display:grid;place-items:center;color:#fff;font-weight:600}
.cnt{border-radius:11px;min-width:20px;padding:0 6px;font-size:12px;font-weight:700;line-height:20px;text-align:center;box-sizing:border-box}
.photo{position:relative;height:150px;display:flex}.photo i{flex:1}
.photo b{position:absolute;left:0;right:0;bottom:0;height:42px;background:linear-gradient(#5f8fa8,#2f5f70)}
.voice{display:flex;gap:10px;align-items:center}.pl{width:40px;height:40px;border-radius:50%;display:grid;place-items:center;flex:none}
.wave{display:flex;gap:2px;align-items:flex-end}.wave i{width:2px;border-radius:1px;display:block}
.rep{border-left:3px solid;border-radius:4px;padding:3px 8px;margin-bottom:4px;font-size:13px}
.svc{align-self:center;border-radius:12px;padding:2px 12px;font-weight:600;font-size:13px}
/* desktop */
.desk{display:flex;width:800px;height:540px;border-radius:8px;overflow:hidden;border:1px solid #3a3a3a;font-size:14px}
.dleft{width:280px;flex:none;overflow:hidden}.dhead{display:flex;align-items:center;gap:14px;padding:10px 12px 10px 16px}
.dsearch{flex:1;border-radius:18px;padding:7px 14px}
.drow{display:flex;gap:11px;padding:7px 11px;align-items:center}.dmeta{flex:1;min-width:0}
.dl1,.dl2{display:flex;justify-content:space-between;align-items:center;gap:6px}.dl1 b{display:flex;gap:4px;align-items:center;font-weight:600}
.dl1 span{font-size:13px;display:flex;align-items:center;gap:3px}.dl2{margin-top:2px}.dl2>span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dright{flex:1;display:flex;flex-direction:column;min-width:0}.dtop{display:flex;justify-content:space-between;align-items:center;padding:7px 18px}
.ticons{display:flex;gap:20px}.dhist{flex:1;display:flex;flex-direction:column;justify-content:flex-end;gap:5px;padding:10px 14px;overflow:hidden}
.dm{max-width:72%;border-radius:14px;padding:6px 11px 6px}.dm.in{align-self:flex-start;border-bottom-left-radius:4px}.dm.out{align-self:flex-end;border-bottom-right-radius:4px}
.dt{float:right;font-size:12px;margin:6px 0 -5px 12px;display:inline-flex;gap:3px;align-items:center;position:relative;top:2px}
.dm,.am,.svc{flex:none}.pb{padding:0!important;overflow:hidden}.dm.pb{width:330px}.am.pb{width:240px}.pb .cap{padding:6px 10px 7px}
.dcomp{display:flex;align-items:center;gap:16px;padding:11px 16px}
/* android */
.phone{width:280px;height:606px;border-radius:22px;border:1px solid #3a3a3a;overflow:hidden;display:flex;flex-direction:column;position:relative;font-family:Roboto,system-ui,sans-serif}
.ahead{display:flex;align-items:center;gap:22px;padding:16px 16px 12px}
.ahist{flex:1;display:flex;flex-direction:column;justify-content:flex-end;gap:5px;padding:8px;overflow:hidden;font-size:14px}
.am{max-width:86%;border-radius:14px;padding:6px 10px}.am.in{align-self:flex-start;border-bottom-left-radius:4px}.am.out{align-self:flex-end;border-bottom-right-radius:4px}
.at{float:right;font-size:11px;margin:6px 0 -4px 10px;display:inline-flex;gap:2px;align-items:center;position:relative;top:2px}

.ell{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cover{position:relative;width:42px;height:42px;border-radius:50%;background:linear-gradient(135deg,#6b2b3a,#1b2b4a);display:grid;place-items:center;flex:none}
.cover .dl{position:absolute;right:-3px;bottom:-3px;width:16px;height:16px;border-radius:50%;display:grid;place-items:center}
.abot{display:flex;justify-content:space-between;align-items:center;padding:12px 20px 16px;font-weight:600;font-size:14px}
.alist{flex:1;overflow:hidden}.arow{display:flex;gap:12px;padding:0 0 0 10px;align-items:center}
.ameta{flex:1;min-width:0;border-bottom:1px solid;padding:9px 12px 9px 0}
.al1,.al2{display:flex;justify-content:space-between;align-items:center;gap:6px;font-size:14px}.al1 b{display:flex;gap:4px;align-items:center;font-weight:600;white-space:nowrap}
.al2>span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ar{display:flex;gap:4px;align-items:center;font-size:12px}
.pinchip{display:inline-flex;gap:2px;align-items:center;border-radius:9px;padding:0 5px}
.fab{position:absolute;right:16px;bottom:62px;width:52px;height:52px;border-radius:50%;display:grid;place-items:center;box-shadow:0 2px 6px #0008}'''

def write_preview(theme, all_vals, android_vals=None):
    android_vals = android_vals or {}
    body = ''.join(preview_section(theme, n, v, android_vals.get(n)) for n, v in all_vals.items())
    with open(os.path.join(theme.root, 'preview.html'), 'w', encoding='utf-8') as f:
        f.write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{theme.title}</title>'
                f'<style>{STYLE}</style></head><body>{body}</body></html>')
