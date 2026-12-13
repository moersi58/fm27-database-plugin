# Beispiel: eine erloschene Nation wiederherstellen

[← Zurück zur Startseite](../README.de.md)

So könnte ein Projekt aussehen, am Beispiel **Südjemen**. Du schreibst nur die Sätze, die KI schlägt
die Kennungen nach und baut die Datei. Das Plugin bringt nichts davon fertig mit: Alles entsteht
aus deiner eigenen Datenbank und deinen Angaben.

```mermaid
flowchart LR
    A["1 Nation"] --> B["2 Orte"] --> C["3 Vereine"] --> D["4 Liga und Pokal"] --> E["5 Personen"] --> F(["6 Spielen"])
```

### 1. Die Nation auswählen

> 💬 *Welche erloschenen Nationen kann ich wiederbeleben? Ich möchte den Südjemen, als Mitglied in Asien.*

Neue Nationen lassen sich nicht anlegen. Die Datenbank enthält aber ungenutzte Einträge erloschener
Staaten, die man füllen kann. Die KI setzt Kontinent und auf Wunsch die Koeffizienten der
Nationalmannschaft.

### 2. Orte dem Land zuordnen

> 💬 *Ordne Aden und diese Städte dem Südjemen zu: …*

Jeder Ort bekommt die neue Nation. Fehlende Orte können neu angelegt werden.

### 3. Vereine umziehen lassen

> 💬 *Verschiebe alle Vereine aus diesen Städten in den Südjemen. Die zweiten Mannschaften auch.*

Die Ligen, die sie verlassen, müssen wieder aufgefüllt werden. Die KI prüft das an den
Vereinszahlen und fragt dich, wer nachrückt.

### 4. Wettbewerbe und Regeln

> 💬 *Lege zwei Ligen mit je 12 Vereinen an, zwei Auf- und Absteiger, dazu einen Pokal.
> Transferfenster Juli bis August und Januar, höchstens drei Ausländer.*

Einstellen lassen sich unter anderem Ligaebenen, Auf- und Abstieg, Pokale und Supercup,
Saisontermine, Transferfenster, Spielpausen, Ausländerregeln und Reserveteams.

### 5. Personen

> 💬 *Alle, die in diesen Städten geboren sind, sollen die südjemenitische Nationalität bekommen.*

Die KI sucht die Personen und nennt dir die Anzahl, bevor sie die Änderung baut.

### 6. Bauen und spielen

> 💬 *Baue alles als .fmf und kopiere sie ins Spiel.*

Du startest eine neue Karriere mit der Datei. Danach:

> 💬 *Was steht im Fehlerprotokoll? Behebe das.*

## Was dabei zu beachten ist

- Rechne mit mehreren Runden: bauen, spielen, Fehler beheben.
- Regeln werden für eine Nation neu aufgebaut. Die fertigen Originalregeln des Spiels werden nicht
  gelesen. Ändern lassen sich eigene Editor-XML-Dateien.
- Regionalstaffeln gibt es nur mit Aufstiegsplayoff.
- Neue Personen lassen sich nicht anlegen.
