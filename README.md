# kittylauncher-widgets

Widget-Store für [kittylauncher](https://github.com/FaeArtz/kittylauncher). Die Widgets sind in OWL geschrieben,
der Widget-Sprache von Omalauncher, und laufen in beiden.

## Aufbau

```
widgets/<id>/widget.owl   ein Widget pro Ordner, id aus a-z, 0-9 und -
catalog.json              wird gebaut, nicht von Hand ändern
scripts/build-catalog.py  prüft alle Widgets und schreibt catalog.json
```

Die App lädt `catalog.json` und von dort die einzelnen Dateien. Jede Datei wird gegen ihre SHA-256-Summe aus dem
Katalog geprüft. Bevor ein Widget dazukommt, zeigt die App, was es darf: Befehle im Arch, Verbindungen (mit Host),
Dateien, Android-Daten, Aktionen. Die Rechte rechnet sie selbst aus dem Quelltext aus, der Katalog dient nur der
Anzeige vorher. Später lassen sie sich pro Widget wieder entziehen.

## Ein Widget einreichen

1. Ordner `widgets/<id>/` mit `widget.owl` anlegen. Ins `meta` gehören `owl`, `description`, `version`,
   `license` und `author`.
2. `scripts/build-catalog.py` ausführen. Das prüft das Widget so, wie die App es lädt (laden, rendern, jeden
   Canvas zeichnen), und schreibt `catalog.json`. Braucht einen kittylauncher-Checkout daneben
   (`../kittylauncher`, sonst `KITTYLAUNCHER=<pfad>`).
3. Pull Request mit beidem.

Was nicht reinkommt: Widgets, die Daten ungefragt irgendwohin schicken, Befehle, die etwas verändern, ohne dass man
es antippt, und alles, was nur mit Tracking oder Werbung funktioniert. Bei neuer Version die `version` im `meta`
erhöhen. Kommen dabei Rechte dazu, fragt die App beim Update noch einmal.

## Lizenz

Jedes Widget nennt seine Lizenz im `meta`. Die Widgets von FaeArtz stehen unter MIT.
