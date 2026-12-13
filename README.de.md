# FM27 Database Builder – Plugin für Claude Code

[English](README.md) · **Deutsch**

Baue eigene Datenbank-Erweiterungen und Ligasysteme für den **Football Manager 27**, indem du Claude
in normaler Sprache beschreibst, was du haben willst.

Das Plugin enthält die Werkzeuge und die Anleitungen, die Claude dafür braucht. Es enthält **keine
Datenbankänderungen und keine Spieldaten**: Alles wird aus deiner eigenen Installation gelesen, auf
deinem eigenen Rechner.

> Frühe Version: Die neuesten Funktionen sind noch nicht vollständig im Spiel getestet.

## Was du damit machen kannst

- Vereine, Stadien, Städte und Wettbewerbe umbenennen oder ändern
- Ligasysteme mit Auf- und Abstieg und Pokalen anlegen
- Vereine in ein anderes Land verschieben oder eine erloschene Nation wiederbeleben
- Viele Personen auf einmal ändern, zum Beispiel die Nationalität nach Geburtsort
- Eine ladefertige `.fmf`-Datei bauen und danach das Fehlerprotokoll des Spiels auswerten

## Installation

Du brauchst:

- den Football Manager 27 und den FM27 Editor (eigene Lizenz, Steam)
- [Claude Code](https://claude.com/claude-code)
- [uv](https://docs.astral.sh/uv/) (Windows: `winget install --id=astral-sh.uv -e`)

In Claude Code:

```text
/plugin marketplace add moersi58/fm27-database-claude-plugin
/plugin install fm27-database-builder@fm27-database-claude-plugin
```

Starte Claude Code neu und sage **„Richte den FM27 Editor ein“**. Danach frag einfach, zum Beispiel:

- „Benenne Verein X um und baue eine .fmf daraus.“
- „Lege für Land X eine zweite Liga mit 16 Vereinen an.“
- „Ich habe mit der Datei eine Karriere gestartet. Was steht im Fehlerprotokoll?“

Mache nach einem Spiel- oder Plugin-Update die Einrichtung erneut, damit die Indizes neu gebaut werden.

## Gut zu wissen

- Neue Nationen und neue Personen können nicht angelegt werden.
- Die Personensuche kann Leute übersehen.
- Regionalstaffeln gibt es nur mit Aufstiegsplayoff.

## Herkunft

Grundlage ist [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) von fmmodder (MIT),
erweitert um Werkzeuge für Datenbank-Erweiterungen und als Plugin verpackt. Kein offizielles Produkt
von Sports Interactive oder SEGA.

Technische Details (auf Englisch): [README.md](README.md#technical-reference)
