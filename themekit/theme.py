"""Theme: everything that differs between theme families, in one object.

A theme folder holds
  base/colors.tdesktop-theme   the master (Desktop format); its accent is variant 'hue=None'
  base/background.jpg          Desktop chat wallpaper, packed into every .tdesktop-theme
  base/night.attheme           Android starting point (Telegram Android's built-in Night theme)
  build_themes.py              a Theme(...) plus run(theme)
and gets desktop/, android/ and preview.html written next to them.
"""
import os
import re
from dataclasses import dataclass, field
from typing import Callable, Optional

# bright accents (yellow, lime...): black text on filled accent surfaces
DARK_TEXT = {'activeButtonFg': '#000000', 'activeButtonFgOver': '#000000', 'dialogsUnreadFg': '#000000'}

# Desktop keys never hue-rotated: meaning-carrying colors and the varied avatar/name palette
DESKTOP_KEEP = {
    'titleButtonCloseBgOver', 'attentionButtonFg', 'attentionButtonFgOver',
    'attentionButtonBgOver', 'attentionButtonBgRipple', 'activeLineFgError',
    'boxTextFgError', 'callHangupBg', 'callHangupRipple', 'callAnswerBg',
    'callAnswerRipple', 'callAnswerBgOuter', 'callArrowMissedFg', 'youtubePlayIconBg',
}
DESKTOP_KEEP_PREFIX = ('historyPeer', 'mediaviewFile')

# Android keys never recolored (their names carry the meaning)
ANDROID_KEEP = re.compile(r'avatar_(background2?|backgroundInProfile|nameInMessage)(Red|Orange|Violet|Green|Cyan|Blue|Pink)'
                          r'|Red|Green|Orange|Violet|Cyan|Pink|Yellow|chat_attach(?!ActiveTab|UnactiveTab)|premium|Gift')


@dataclass
class Theme:
    root: str                       # the theme folder (usually os.path.dirname(__file__))
    prefix: str                     # output file prefix, e.g. 'amoled-'
    title: str                      # preview.html page title
    # name -> dict(hue=OKLCH degrees or None for the master's own hue,
    #              light=brighten bright accents (0..~0.2), fixed={key: '#hex'} written as-is)
    variants: dict
    keep: set = field(default_factory=lambda: set(DESKTOP_KEEP))
    keep_prefix: tuple = DESKTOP_KEEP_PREFIX
    hue_key: str = 'windowBgActive'           # master key whose hue defines the master accent
    # Android
    android_map: dict = field(default_factory=dict)   # overrides/additions to android.DEFAULT_MAP
    android_keep: re.Pattern = ANDROID_KEEP
    # lightness curve for the Android base's greys (OKLCH L -> L); None keeps them as they are
    android_grey: Optional[Callable[[float], float]] = None
    # (top, middle, bottom) OKLCH lightness of the outgoing-bubble gradient, or None for solid bubbles
    android_bubble_gradient: Optional[tuple] = None
    preview_chat_bg: str = '#000'   # chat background in preview.html (Desktop wallpaper stand-in)

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    @property
    def master(self):
        return self.path('base', 'colors.tdesktop-theme')
