"""themekit: build families of Telegram themes (Desktop + Android) from one master theme.

A theme folder's build_themes.py describes the family with a Theme and calls run().
See README.md at the repository root.
"""
from .cli import build, run
from .theme import ANDROID_KEEP, DARK_TEXT, DESKTOP_KEEP, DESKTOP_KEEP_PREFIX, Theme

__all__ = ['Theme', 'run', 'build', 'DARK_TEXT', 'DESKTOP_KEEP', 'DESKTOP_KEEP_PREFIX', 'ANDROID_KEEP']
