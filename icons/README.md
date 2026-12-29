# Pixel icons

Icon packs for [kittylauncher](https://github.com/FaeArtz/kittylauncher). A pack is one text file, so you can draw it in any
editor, on your phone too.

```
name: My icons
author: you
version: 1.0
license: CC0-1.0
about: one short line for the store
style: cat
color: a ff9ecb
color: b 241c38

[camera] com.example.camera org.example.othercamera
............
....####....
.##########.
.###....###.
.##..##..##.
.##.####.##.
.##.####.##.
.##..##..##.
.###....###.
.##########.
............
............
```

- `[name]` starts an icon, the package names behind it say which apps get it. They are optional if the name is one of the
  symbols below, then every app with that symbol gets your icon.
- `.` is see-through. Every other character is a color from the top of the file, `#` is the launcher's lilac.
- Icons are square, 8x8 to 32x32. Leave an empty line between them.
- Icons in 12x12 that only use `#` are drawn in the pack's `style`: `plain`, `shaded` or `cat`. All others look exactly
  as you drew them.
- Apps your pack doesn't know keep their own icon, turned into pixels.

Symbols: `phone`, `messages`, `mail`, `camera`, `gallery`, `browser`, `settings`, `music`, `calendar`, `clock`, `files`, `calculator`, `terminal`, `store`, `maps`, `contacts`, `games`, `video`, `notes`, `wallet`, `lock`, `weather`, `download`, `kitty`, `heart`, `book`, `spark`, `cart`, `train`, `cup`, `key`, `shield`, `headphones`, `tv`, `chart`, `palette`, `wrench`, `mic`.

## Try it and send it in

1. In kittylauncher: settings, colors and icons, "use my own icon file". If something is wrong, it names the line.
2. Tap "send to the store" under your pack. The text is copied and GitHub opens. Paste it, then follow GitHub's buttons to
   the pull request. You need a GitHub account.

On a computer you can also put the file into `icons/<id>/icons.txt` and open a pull request. `icons.json` is written after
the merge, leave it alone. If you already have small PNGs, `scripts/build-icons.py --from-png <folder> "<name>"` turns them
into a pack.

Only send pictures you drew yourself or may pass on, and name the license. No copied logos.
Raise the `version` when you change something.
