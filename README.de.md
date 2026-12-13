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

<p align="center">Baue eigene Datenbank-Erweiterungen und Ligasysteme für den <b>Football Manager 27</b>, indem du einer KI einfach beschreibst, was du haben willst: als Plugin für Claude Code oder als MCP-Server für GPT über Codex CLI.</p>

> [!IMPORTANT]
> **Ohne Datenbankänderungen und ohne Spieldaten.** Alles wird aus deiner eigenen Installation gelesen, auf deinem eigenen Rechner.

> [!NOTE]
> Frühe Version: Die neuesten Funktionen sind noch nicht vollständig im Spiel getestet.

## ✨ Was du damit machen kannst

<table>
<tr>
<td width="33%" valign="top" align="center"><h3>✏️<br/>Bearbeiten</h3>Vereine, Stadien, Städte und Wettbewerbe umbenennen</td>
<td width="33%" valign="top" align="center"><h3>🏆<br/>Ligen</h3>Auf- und Abstieg und Pokale</td>
<td width="33%" valign="top" align="center"><h3>🌍<br/>Nationen</h3>Vereine verschieben oder eine erloschene Nation wiederbeleben</td>
</tr>
<tr>
<td width="33%" valign="top" align="center"><h3>👥<br/>Personen</h3>Viele auf einmal ändern, z. B. Nationalität nach Geburtsort</td>
<td width="33%" valign="top" align="center"><h3>📦<br/>Bauen</h3>Eine ladefertige <code>.fmf</code>-Datei</td>
<td width="33%" valign="top" align="center"><h3>🩺<br/>Fehler suchen</h3>Danach das Fehlerprotokoll des Spiels auswerten</td>
</tr>
</table>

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
- Die Personensuche kann Leute übersehen.
- Regionalstaffeln gibt es nur mit Aufstiegsplayoff.
- Nach einem Spiel- oder Plugin-Update die Einrichtung wiederholen.

## 📚 Mehr

[Rezepte](skills/fm27-editor/recipes.md) · [Technische Details](docs/reference.md) (beides auf Englisch)

---

<sub>Grundlage ist [fm27-editor-mcp](https://github.com/fmmodder/fm27-editor-mcp) von fmmodder (MIT), erweitert um Werkzeuge für Datenbank-Erweiterungen und als Plugin verpackt. Kein offizielles Produkt von Sports Interactive oder SEGA.</sub>
