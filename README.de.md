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

<p align="center">Durchsuche deine Datenbank im <b>Football Manager 27</b> und baue eigene Erweiterungen und Ligasysteme, indem du einer KI einfach beschreibst, was du haben willst: als Plugin für Claude Code oder als MCP-Server für GPT über Codex CLI.</p>

<p align="center">
<a href="#-was-du-damit-machen-kannst"><b>Funktionen</b></a> ·
<a href="#-nachschlagen"><b>Nachschlagen</b></a> ·
<a href="#-loslegen"><b>Loslegen</b></a> ·
<a href="#-gut-zu-wissen"><b>Gut zu wissen</b></a>
</p>

> [!IMPORTANT]
> **Ohne Datenbankänderungen und ohne Spieldaten.** Alles wird aus deiner eigenen Installation gelesen, auf deinem eigenen Rechner. Deine Spieldateien werden nie verändert.

> [!NOTE]
> Frühe Version: Die neuesten Funktionen, darunter Namen, Kader und Vereinsdetails, sind noch nicht vollständig getestet.

## ✨ Was du damit machen kannst

<table>
<tr>
<td width="33%" valign="top" align="center"><h3>🔎<br/>Erkunden</h3>Spieler, Kader, Vereine, Stadien und Wettbewerbe</td>
<td width="33%" valign="top" align="center"><h3>✏️<br/>Bearbeiten</h3>Vereine, Stadien, Städte und Wettbewerbe umbenennen</td>
<td width="33%" valign="top" align="center"><h3>🏆<br/>Ligen</h3>Auf- und Abstieg und Pokale</td>
</tr>
<tr>
<td width="33%" valign="top" align="center"><h3>🌍<br/>Nationen</h3>Vereine verschieben oder eine erloschene Nation wiederbeleben</td>
<td width="33%" valign="top" align="center"><h3>👥<br/>Personen</h3>Viele auf einmal ändern, z. B. Nationalität nach Geburtsort</td>
<td width="33%" valign="top" align="center"><h3>📦<br/>Bauen</h3>Eine ladefertige <code>.fmf</code>-Datei, danach das Fehlerprotokoll auswerten</td>
</tr>
</table>

## 🔎 Nachschlagen

| | Das bekommst du |
|:--|:--|
| 🧑 **Personen** | Vor- und Nachname, Geburtsdatum, Nationalität, Geburtsort. Suche nach Name, Nationalität oder Geburtsort |
| 👕 **Kader** | Alle Spieler in den Teams eines Vereins |
| 🛡️ **Vereine** | Stadt, Stadion, Reputation, Liga |
| 🏟️ **Stadien** | Stadt, Kapazität, Sitzplätze, Ausbau- und genutzte Kapazität |
| 🏆 **Wettbewerbe** | Ebene in der Ligapyramide und Reputation |

> 💬 *Zeig mir den Kader von Verein X.*
>
> 💬 *Finde alle mit dem Namen Y aus Land Z.*
>
> 💬 *Wie groß ist das Stadion von Verein X, und auf welcher Ligaebene spielt er?*

**Wo legt dein Spiel seine Dateien ab?** Zu Beginn jeder Sitzung fragt die KI nach dem Benutzerordner des Spiels, in dem `editor data` liegt. Sie schlägt die gefundenen Ordner vor, du kannst auch einen anderen Pfad eingeben.

**Mehrere Datenbankversionen installiert?** Die KI schlägt sie dir zur Auswahl vor und fragt, welche sie lesen soll (FM27-Versionen ab `2700`). Die Wahl gilt für die laufende Sitzung.

<details>
<summary><b>Was nicht gelesen werden kann</b></summary>

<br/>

- Spielerattribute, Positionen, Verträge und Vereinsfinanzen.
- Ob jemand im Kader nur ausgeliehen ist.
- Einzelne Personen und Kadereinträge, die sich nicht sicher zuordnen lassen. Sie werden gezählt, nicht geraten.
- Editor-Dateien (`.fmf`) und Spielstände: Gelesen wird nur die Basisdatenbank deiner Installation.

</details>

## 🌍 Beispiel: eine Nation wiederherstellen

> 💬 *Belebe den Südjemen wieder, ordne ihm seine Städte und Vereine zu und lege zwei Ligen und einen Pokal an.*

**[Das ganze Beispiel Schritt für Schritt →](docs/beispiel-nation.md)**

## ✅ Was bereits geht

Mit den Funktionen dieses Werkzeugs ist schon eine komplette Datei entstanden, die die **DDR**
wiederherstellt. Sie selbst ist nicht Teil des Plugins.

| Damit gebaut | So könntest du fragen |
|:--|:--|
| 🌍 Erloschene Nation wiederbelebt, mit Europa-Koeffizienten | *Belebe Land X wieder und mach es zum Mitglied in Europa.* |
| 🏙️ Städte dem Land zugeordnet | *Ordne alle Städte in diesem Gebiet Land X zu.* |
| 👕 Vereine samt zweiten Mannschaften umgezogen | *Verschiebe diese Vereine nach Land X, die Reserven auch.* |
| 🏆 Vier Ligaebenen, Pokal, Supercup, Reserveliga | *Lege vier Ligen mit Auf- und Abstieg an, dazu Pokal und Supercup.* |
| 📅 Saisontermine, Transferfenster, Winterpause | *Winterpause von Mitte Dezember bis Mitte Februar.* |
| ✏️ Verein, Stadion und Wettbewerb umbenannt | *Benenne das Stadion von Verein X um.* |
| 👥 Nationalität nach Geburtsort geändert | *Alle, die in diesen Städten geboren sind, bekommen die Nationalität von Land X.* |

*„Damit gebaut“ heißt: Die Datei wurde so erzeugt. Nicht jeder Punkt ist über mehrere Spielzeiten
im Spiel geprüft.*

**🧪 Neu und noch nicht erprobt:** Personensuche nach Namen, Kader, Vereins- und Stadiondetails, der
direkte Weg von der Änderung zur `.fmf`, die Auswertung des Fehlerprotokolls, Zeitungen, Sender,
Fanmedien und Journalisten anlegen und ändern, Spieler und Personal anlegen und ändern, Attribute, Positionen und Vertrag eines Spielers lesen, Regionalstaffeln mit direktem Aufstieg und das
Zusammenführen mehrerer `.fmf`-Dateien mit Konfliktliste.

**⛔ Noch nicht im Plugin:** Medien nachschlagen, die nur in der Datenbank des Spiels stehen, sowie
direkter Aufstieg und Playoff gemischt in einer Regionalebene.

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

### 3️⃣ Sagen, was du haben willst

> 💬 *Benenne Verein X um und baue eine .fmf daraus.*
>
> 💬 *Lege für Land X eine zweite Liga mit 16 Vereinen an.*
>
> 💬 *Ich habe mit der Datei eine Karriere gestartet. Was steht im Fehlerprotokoll?*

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

## 🧭 Gut zu wissen

- Neue Nationen und neue Personen können nicht angelegt werden.
- Die erste Frage nach Personen oder Kadern dauert etwa eine Minute, weil ein lokaler Zwischenspeicher gebaut wird.
- Die Personensuche kann Leute übersehen.
- Regionalstaffeln gibt es nur mit Aufstiegsplayoff.
- Zu Beginn jeder Sitzung fragt die KI, wo der Benutzerordner des Spiels liegt. Der im Spiel eingestellte Ordner wird vorgeschlagen.

## 📚 Mehr

[Rezepte](skills/fm27-editor/recipes.md) · [Technische Details](docs/reference.md) (beides auf Englisch)

---

<sub>Grundlage ist [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) von fmmodder (MIT), erweitert um Werkzeuge für Datenbank-Erweiterungen und als Plugin verpackt. Kein offizielles Produkt von Sports Interactive oder SEGA.</sub>
