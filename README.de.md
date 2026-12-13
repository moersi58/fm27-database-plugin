<p align="center"><img src="docs/img/header-de.svg" alt="FM27 Database Builder" width="100%"></p>

<p align="center">
<a href="README.md"><img src="https://img.shields.io/badge/ENGLISH-6e7681?style=for-the-badge" alt="English"></a>
<a href="README.de.md"><img src="https://img.shields.io/badge/DEUTSCH-127a4a?style=for-the-badge" alt="Deutsch"></a>
</p>

<div align="center">

![FM27](https://img.shields.io/badge/Football%20Manager-27-127a4a)
![Claude Code](https://img.shields.io/badge/Claude%20Code-Plugin-d97757)
![Codex CLI](https://img.shields.io/badge/Codex%20CLI-MCP-10a37f)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab)
![MIT](https://img.shields.io/badge/License-MIT-lightgrey)

</div>

<h3 align="center">Deine Ideen. Deine Fußballwelt. Die KI kennt das Handwerk.</h3>

<p align="center">Ein Werkzeugkasten für den <b>Football Manager 27</b>: Du beschreibst in normaler Sprache, was du bauen willst, und bekommst eine ladefertige <code>.fmf</code>-Datei.<br/>Das Plugin weiß, <b>wie</b> etwas geht. <b>Was</b> entsteht, bestimmst du.</p>

<p align="center">
<a href="#-der-werkzeugkasten"><b>Werkzeugkasten</b></a> ·
<a href="#-so-klingt-das"><b>Beispiele</b></a> ·
<a href="#-loslegen"><b>Loslegen</b></a> ·
<a href="#-stand-der-dinge"><b>Stand der Dinge</b></a>
</p>

> [!IMPORTANT]
> **Keine fertigen Inhalte, keine Spieldaten.** Alles wird aus deiner eigenen Installation gelesen, auf deinem eigenen Rechner. Die Datenbank des Spiels wird nie verändert.

## 🧰 Der Werkzeugkasten

<table>
<tr>
<td width="33%" valign="top" align="center"><h3>👤<br/>Spieler &amp; Personal</h3>Anlegen, ändern oder entfernen: Attribute, Positionen, Vertrag, Potenzial, Laufbahn, Verletzungen, Beziehungen</td>
<td width="33%" valign="top" align="center"><h3>🛡️<br/>Vereine &amp; Orte</h3>Vereine, Stadien, Städte und Wettbewerbe bearbeiten und umbenennen</td>
<td width="33%" valign="top" align="center"><h3>🏆<br/>Ligen &amp; Pokale</h3>Eigene Pyramiden mit Auf- und Abstieg, Regionalstaffeln, Playoffs, Terminen</td>
</tr>
<tr>
<td width="33%" valign="top" align="center"><h3>🌍<br/>Nationen</h3>Vereine umziehen oder eine erloschene Nation wiederbeleben, samt Europa</td>
<td width="33%" valign="top" align="center"><h3>📰<br/>Medien</h3>Zeitungen, Sender, Fanmedien und Journalisten</td>
<td width="33%" valign="top" align="center"><h3>📦<br/>Bauen &amp; Prüfen</h3><code>.fmf</code> erzeugen, Dateien zusammenführen, Konflikte und Fehlerprotokoll lesen</td>
</tr>
</table>

## 💬 So klingt das

| Du sagst | Das passiert |
|:--|:--|
| *Zeig mir den Kader von Verein X.* | Alle Spieler der Teams, mit Geburtsdatum und Nationalität |
| *Wie gut ist Spieler Y, und was verdient er?* | Attribute, Positionen, Fähigkeit und Vertrag aus deiner Datenbank |
| *Heb seinen Abschluss um zwei Punkte an.* | Genau diese Änderung landet in der Datei |
| *Leg einen 17-jährigen Stürmer für Verein X an.* | Neuer Spieler; was du offen lässt, füllt das Spiel |
| *Alle aus diesen Städten bekommen die Nationalität von Land X.* | Viele Personen auf einmal |
| *Vier Ligen mit Auf- und Abstieg, dazu ein Pokal.* | Komplettes Ligasystem |
| *Erfinde mit mir eine Regionalzeitung für meine Stadt.* | Neue Zeitung samt Journalisten |
| *Entferne alle, die ab 2008 geboren sind.* | Erst die Anzahl, dann dein Ja |
| *Führe meine beiden Dateien zusammen.* | Erst die Konfliktliste, dann deine Entscheidung |
| *Ich habe damit eine Karriere gestartet. Gab es Fehler?* | Auswertung des Fehlerprotokolls |

## 🌍 Beispiel: eine Nation wiederherstellen

> 💬 *Belebe den Südjemen wieder, ordne ihm seine Städte und Vereine zu und lege zwei Ligen und einen Pokal an.*

**[Das ganze Beispiel Schritt für Schritt →](docs/beispiel-nation.md)**

Mit den Funktionen dieses Werkzeugs ist schon eine komplette Datei entstanden, die die **DDR** wiederherstellt: Städte, Vereine, vier Ligaebenen, Pokal, Supercup, Europa-Koeffizienten. Sie selbst ist nicht Teil des Plugins.

## ⚙️ So läuft es ab

```mermaid
flowchart LR
    A(["💬 Du beschreibst es"]) --> B["🔎 Die KI schlägt in deiner<br/>Datenbank nach"] --> C["📦 Baut die .fmf"] --> D(["⚽ Du spielst sie in FM27"])
    D -- "Fehlerprotokoll" --> B
```

## 🚀 Loslegen

### Das brauchst du

- Football Manager 27 und den FM27 Editor (eigene Lizenz, Steam)
- [Claude Code](https://claude.com/claude-code)
- [uv](https://docs.astral.sh/uv/) &nbsp;(Windows: `winget install --id=astral-sh.uv -e`)

Die Schritte hier gelten für Claude Code. Für GPT siehe [GPT / Codex CLI](#-gpt--codex-cli).

### 1️⃣ Plugin installieren (in Claude Code)

```text
/plugin marketplace add moersi58/fm27-database-plugin
/plugin install fm27-database-plugin@fm27-database-plugin
```

### 2️⃣ Claude Code neu starten und sagen: **„Richte den FM27 Editor ein“**

### 3️⃣ Sagen, was du bauen willst

Zu Beginn jeder Sitzung fragt die KI, wo der Benutzerordner deines Spiels liegt, und schlägt die gefundenen Ordner vor. Sind mehrere Datenbankversionen installiert (ab `2700`), wählst du auch diese aus.

> [!TIP]
> **Du hattest schon eine ältere Version?** `/plugin marketplace update fm27-database-plugin` ausführen und Claude Code neu starten. Die lokalen Zwischenspeicher bauen sich selbst neu auf.

## 🤖 GPT / Codex CLI

Die Werkzeuge sind ein normaler MCP-Server und nicht an Claude gebunden. Die Plugin-Installation oben gilt nur für Claude Code; bei OpenAIs Codex CLI trägst du den Server selbst ein. Mit Codex noch nicht getestet.

Einmal herunterladen und einrichten:

```powershell
git clone https://github.com/moersi58/fm27-database-plugin.git
```
```powershell
uv run --project fm27-database-plugin fm27-editor-mcp init
```

Dann in `~/.codex/config.toml` eintragen, mit deinem Pfad:

```toml
[mcp_servers.fm27-editor]
command = "uv"
args = ["run", "--project", "C:\\path\\to\\fm27-database-plugin", "fm27-editor-mcp"]
```

Lass zuerst `skills/fm27-editor/SKILL.md` und `recipes.md` aus diesem Ordner lesen. Die ChatGPT-App kann lokale Server nicht direkt starten, siehe [technische Referenz](docs/reference.md).

## 🧭 Stand der Dinge

> [!NOTE]
> Frühe Version. Die neueren Bausteine (Spieler und Personal, Medien, Regionalstaffeln mit direktem Aufstieg, Zusammenführen, Personen entfernen) sind automatisch getestet, aber noch nicht im Spiel erprobt. Auch die DDR-Datei ist nicht über mehrere Spielzeiten geprüft.

**Das geht noch nicht**

- Neue Nationen anlegen.
- Schiedsrichter und Berater neu anlegen (ändern und löschen geht).
- Medien nachschlagen, die nur in der Datenbank des Spiels stehen.
- Direkten Aufstieg und Playoff in einer Regionalebene mischen.

<details>
<summary><b>Was nicht gelesen werden kann</b></summary>

<br/>

- Attribute des Personals, Vertragsklauseln, Spielgewohnheiten, Verletzungen, Laufbahnen und Vereinsfinanzen.
- Ob jemand im Kader nur ausgeliehen ist; Verträge von Leihspielern sind nicht geprüft.
- Einzelne Personen und Kadereinträge, die sich nicht sicher zuordnen lassen. Sie werden gezählt, nicht geraten.
- Editor-Dateien (`.fmf`, außer Medien) und Spielstände: Nachgeschlagen wird in der Basisdatenbank deiner Installation.

</details>

Die erste Frage nach Personen oder Kadern dauert ein paar Minuten, weil ein lokaler Zwischenspeicher gebaut wird.

## 📚 Mehr

[Rezepte](skills/fm27-editor/recipes.md) · [Technische Details](docs/reference.md) (beides auf Englisch)

---

<sub>Grundlage ist [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) von fmmodder (MIT), erweitert um Werkzeuge für Datenbank-Erweiterungen und als Plugin verpackt. Kein offizielles Produkt von Sports Interactive oder SEGA.</sub>
