# telegram-themes

Families of Telegram themes for **Desktop** (`.tdesktop-theme`) and **Android** (`.attheme`),
each built from one master theme into several color variants.

| Family | Variants |
|---|---|
| [AMOLED](AMOLED/#readme) | red, orange, gold, yellow, lime, green, teal, cyan, blue, indigo, purple, magenta, pink |

## Layout

```
themekit/            shared build code (no theme-specific colors)
  color.py           OKLCH color math, hue rotation
  desktop.py         master parsing, Desktop variant builder, `set`
  android.py         Desktop -> Android key mapping (DEFAULT_MAP) and builder
  preview.py         preview.html in the style of Telegram's own theme previews
  screenshots.py     previews/<variant>.png from preview.html (headless Firefox or Chromium)
  cli.py             build / get / set / --only / screenshots
  theme.py           Theme: everything a family can customize
AMOLED/
  build_themes.py    the AMOLED Theme(...) and run()
  base/              master colors.tdesktop-theme, background.jpg, night.attheme
  desktop/ android/  built themes (committed, ready to use)
  preview.html
  previews/          one screenshot per variant, shown in AMOLED/README.md
  README.md          install instructions, screenshots and downloads
```

## Building

```bash
python3 AMOLED/build_themes.py                      # all variants + preview.html
python3 AMOLED/build_themes.py set msgOutBg '#4a0810'   # edit the master, rebuild all
python3 AMOLED/build_themes.py get msgOutBg
python3 AMOLED/build_themes.py --only blue
python3 AMOLED/build_themes.py screenshots          # retake previews/*.png (needs Pillow + Firefox or Chromium)
```

Builds are reproducible: unchanged colors give byte-identical files.

## Starting a new family

1. Copy the AMOLED folder's `base/` and `build_themes.py` into a new folder, e.g. `Midnight/`.
2. Restyle `Midnight/base/colors.tdesktop-theme` in its master accent (the hue of
   `windowBgActive` is the one every variant rotates from). Replace `background.jpg`
   if you want a different Desktop wallpaper.
3. In `Midnight/build_themes.py` set `prefix`, `title` and `variants`, then adjust the
   Android side:
   - `android_map`: overrides for `themekit/android.py`'s `DEFAULT_MAP`. Values are a
     Desktop key, a literal `'#hex'`, `'key/aa'` (that color with alpha `aa`) or
     `'key^0.85'` (that color at OKLCH lightness 0.85).
   - `android_grey`: how the Night base's greys change (`None` keeps them).
   - `android_bubble_gradient`: `(top, middle, bottom)` lightness, or `None` for solid bubbles.
4. Run `python3 Midnight/build_themes.py` and check `Midnight/preview.html`.
5. Run `python3 Midnight/build_themes.py screenshots`, then copy `AMOLED/README.md` to
   `Midnight/README.md` and adapt it, and add the family to the table above.

Things learned the hard way (all in Telegram's source):
- Android draws chat list dividers only in the theme preview, not the real list.
- Android's folder-tab highlight is `actionBarTabLine` at a fixed ~12% opacity.
- Android's outgoing-bubble gradient spans the whole chat screen, not each bubble.
- `chats_pinnedOverlay` is no longer drawn on Android; Desktop has no pinned-chat color at all.
- Desktop themes can't do gradient bubbles; only Telegram's cloud chat themes can.

## License

[MIT](LICENSE)
