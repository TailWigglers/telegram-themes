"""Telegram Android: turn the base .attheme into a variant, copying key colors from Desktop."""
import os

from .color import argb_int, fmt, int_hex, oklch_to_rgb, parse, resolve, to_oklch

# android key -> desktop key (resolved in the built desktop variant) or a literal '#hex'.
# 'key/aa' takes that desktop color with alpha aa (hex), e.g. 'windowBgActive/1a'.
# 'key^0.85' takes that desktop color at OKLCH lightness 0.85 (same hue; chroma scaled along for targets <= 0.6).
DEFAULT_MAP = {
    # backgrounds: lists from the chat list, bars from the top bar, dialogs + section gaps from windowBg
    'windowBackgroundWhite': 'dialogsBg', 'windowBackgroundGray': 'windowBg',
    'chat_wallpaper': 'windowBg', 'actionBarDefault': 'topBarBg',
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
    'windowBackgroundWhiteInputField': 'inputBorderFg', 'windowBackgroundWhiteInputFieldActivated': 'windowBgActive',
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
    # solid by default; Theme.android_bubble_gradient turns these into a screen-wide gradient
    # (MessageDrawable.java: Gradient2 at the top of the chat, Gradient mid, chat_outBubble at the bottom)
    'chat_outBubble': 'msgOutBg', 'chat_outBubbleGradient': 'msgOutBg', 'chat_outBubbleGradient2': 'msgOutBg',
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


def mapping(theme):
    """DEFAULT_MAP with the theme's bubble gradient and overrides applied (key order kept)."""
    result = dict(DEFAULT_MAP)
    if theme.android_bubble_gradient:
        top, mid, bottom = theme.android_bubble_gradient
        result.update({'chat_outBubble': f'msgOutBg^{bottom}', 'chat_outBubbleGradient': f'msgOutBg^{mid}',
                       'chat_outBubbleGradient2': f'msgOutBg^{top}'})
    result.update(theme.android_map)
    return result


def convert_base(hexval, theme, target_hue, light):
    """A base-theme color that no mapping covers: greys follow theme.android_grey, accents take the variant hue."""
    rgb, alpha = parse(hexval)
    L, C, H = to_oklch(*rgb)
    if C < 0.02:
        if theme.android_grey is None:
            return hexval
        return fmt(oklch_to_rgb(theme.android_grey(L), 0, 0), alpha)
    if light and L > 0.45:
        L = min(0.97, L + light * (1 - L) / 0.55)
    return fmt(oklch_to_rgb(L, C, target_hue), alpha)


def source_color(src, dvals):
    """Evaluate one mapping value against the built Desktop variant (see DEFAULT_MAP's notes)."""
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


def read_base(theme):
    pairs = []
    with open(theme.path('base', 'night.attheme'), encoding='utf-8') as f:
        for line in f:
            if '=' in line:
                k, v = line.strip().split('=', 1)
                if v.startswith('#'):          # #AARRGGBB or #RRGGBB
                    n = int(v[1:], 16) | (0 if len(v) == 9 else 0xff000000)
                    v = n - (1 << 32) if n >= 1 << 31 else n
                pairs.append([k, int(v)])
    return pairs


def build_android(theme, name, spec, dvals, target_hue):
    """Write android/<prefix><name>.attheme; return its key -> '#rrggbbaa' dict."""
    amap = mapping(theme)
    pairs = read_base(theme)
    keys = {k for k, _ in pairs}
    for p in pairs:
        if p[0] not in amap and not theme.android_keep.search(p[0]):
            p[1] = argb_int(convert_base(int_hex(p[1]), theme, target_hue, spec.get('light', 0)))
    mapped = {k: source_color(src, dvals) for k, src in amap.items()}
    for p in pairs:
        if p[0] in mapped:
            p[1] = argb_int(mapped[p[0]])
    pairs += [[k, argb_int(v)] for k, v in mapped.items() if k not in keys]
    os.makedirs(theme.path('android'), exist_ok=True)
    with open(theme.path('android', f'{theme.prefix}{name}.attheme'), 'w', encoding='utf-8') as f:
        f.writelines(f'{k}={v}\n' for k, v in pairs)
    return {k: int_hex(v) for k, v in pairs}
