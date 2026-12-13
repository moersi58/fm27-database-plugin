# Example: bring back a nation that no longer exists

[← Back to the start page](../README.md)

This is what a project can look like, using **South Yemen**. You only write the sentences; the AI
looks up the ids and builds the file. The plugin ships none of this: everything is made from your
own database and your choices.

```mermaid
flowchart LR
    A["1 Nation"] --> B["2 Places"] --> C["3 Clubs"] --> D["4 League and cup"] --> E["5 People"] --> F(["6 Play"])
```

### 1. Pick the nation

> 💬 *Which extinct nations can I revive? I want South Yemen, as a member of Asia.*

New nations cannot be created, but the database holds unused records of extinct states that can be
filled. The AI sets the continent and, if you like, the national team coefficients.

### 2. Assign places to the country

> 💬 *Assign Aden and these towns to South Yemen: …*

Each city gets the new nation. Missing places can be created.

### 3. Move clubs

> 💬 *Move all clubs from these cities to South Yemen, reserve sides too.*

The leagues they leave have to be filled again. The AI checks the club counts and asks you who
moves up.

### 4. Competitions and rules

> 💬 *Create two divisions of 12 clubs, two up and two down, and a cup.
> Transfer windows July to August and January, at most three foreign players.*

You can set division levels, promotion and relegation, cups and super cup, season dates, transfer
windows, league breaks, foreign player rules and reserve teams, among others.

### 5. People

> 💬 *Everyone born in these cities gets South Yemeni nationality.*

The AI finds them and tells you how many there are before it builds the change.

### 6. Build and play

> 💬 *Build everything as an .fmf and copy it into the game.*

Start a new career with the file. Afterwards:

> 💬 *What does the game log say? Fix it.*

## Good to know

- Expect several rounds: build, play, fix.
- Rules are built anew for a nation. The game's own shipped rules are not read. Your own editor
  XML files can be edited.
- Regional divisions only come with a promotion playoff.
- New people cannot be created.
