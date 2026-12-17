#!/usr/bin/env python3
"""AMOLED: pure black Telegram themes with a dark-tinted chat list, top bar and message box.

The master is base/colors.tdesktop-theme (red). Every other variant rotates its
accent colors to a new OKLCH hue; Android themes start from base/night.attheme
and copy their key colors from the matching Desktop variant. The shared build
code lives in ../themekit; this file only holds what is specific to AMOLED.

  python3 build_themes.py                  build everything
  python3 build_themes.py get KEY          print a key's value in the master
  python3 build_themes.py set KEY VALUE    change a key in the master, then rebuild all
        e.g. set msgOutBg '#4a0810'   (give accent colors as red shades; they rotate per variant)
  python3 build_themes.py --only blue      build just one variant
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from themekit import DARK_TEXT, Theme, run  # noqa: E402

THEME = Theme(
    root=HERE,
    prefix='amoled-',
    title='AMOLED theme family',
    # hue: OKLCH degrees (None = the master's own red); light: brighten bright accents;
    # fixed: keys written as-is into that variant
    variants={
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
    },
    # Android: chat list and chats pure black (Desktop's list is tinted, Android shares
    # that color with settings), slightly lighter input underline
    android_map={
        'windowBackgroundWhite': '#000000',
        'chat_wallpaper': '#000000',
        'windowBackgroundWhiteInputField': '#333333',
    },
    # push Night's near-black greys down to true black, keep light greys readable
    android_grey=lambda L: max(0.0, (L - 0.2) * 1.25) if L < 0.6 else 0.5 + (L - 0.6) * 1.25,
    # outgoing bubbles: dim at the top of the chat, brightest at the bottom (msgOutBg is ~0.27)
    android_bubble_gradient=(0.19, 0.27, 0.37),
)

if __name__ == '__main__':
    run(THEME)
