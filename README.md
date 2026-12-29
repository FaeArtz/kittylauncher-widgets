# kittylauncher-widgets

The widget store for [kittylauncher](https://github.com/FaeArtz/kittylauncher). The widgets are written in OWL,
the widget language from Omalauncher.

## Layout

```
widgets/<id>/widget.owl   one widget per folder, id made of a-z, 0-9 and -
widgets/<id>/preview.png  a picture of the tile for the store list, optional, 512 KB at most
widgets/<id>/category     one line for the filter in the store, optional: daily, time, music & art, linux, games
                          or pen & paper
icons/<id>/icons.txt      one pixel icon pack per folder, see [icons](icons/README.md)
icons.json                generated from the icon packs after a merge
catalog.json              generated, don't edit it by hand
scripts/build-catalog.py  checks all widgets and writes catalog.json
```

The app loads `catalog.json` and then the single files, and checks each file against its SHA-256 sum from the catalog.
Before you add a widget, the app shows what it may do: commands in Arch, connections (with host), files, phone data,
actions. It works that out from the source itself, the catalog is only for the preview. You can take permissions away
from each widget later.

## Send in a widget

1. Make a folder `widgets/<id>/` with a `widget.owl`. The `meta` needs `owl`, `description`, `version`, `license`
   and `author`.
2. Run `scripts/build-catalog.py`. It checks the widget the way the app loads it (load, render, draw every canvas) and
   writes `catalog.json`. It needs a kittylauncher checkout next to this one (`../kittylauncher`, or
   `KITTYLAUNCHER=<path>`).
3. Open a pull request with both.

What doesn't get in: widgets that send data somewhere without asking, commands that change something without a tap,
and anything that only works with tracking or ads. Raise the `version` in `meta` for updates. If an update needs new
permissions, the app asks again.

## Send in pixel icons

Icon packs are plain text files. How to draw one and send it in, even from your phone: [icons/README.md](icons/README.md).

## License

Every widget names its license in `meta`. The widgets by FaeArtz and the scripts are MIT, see [LICENSE](LICENSE).
