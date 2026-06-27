# Mulligan Coach

Mulligan Coach is a Python command-line tool for evaluating Magic: The Gathering Limited opening hands. It loads a 40-card sample deck, accepts a 7-card hand, and returns a keep/mulligan recommendation plus a hand math report for mana, colors, and curve access.

## What Problem This Solves

Limited mulligan decisions are hard because a hand can look playable while hiding important risks: missing the third land, missing a color, having double-pip cards without enough sources, or relying on a mana creature that is not actually castable. Mulligan Coach makes those risks explicit so a player can understand why a hand is a keep, close keep, or mulligan.

## Project Overview

The project is intentionally small and transparent:

```text
mulligan-coach/
|-- main.py                  # CLI entry point and report printing
|-- data/sample_deck.txt      # 40-card red-green sample deck
|-- skills/parse_deck.py      # Deck parsing and sample card metadata
|-- skills/evaluate_hand.py   # Hand features, recommendation logic, and math report
|-- skills/probability.py     # Hypergeometric and percentile helpers
|-- tests/test_coach.py       # Unit tests for parser, evaluator, and hand math
|-- docs/hand_model.md        # More detailed model notes
```

## How To Run The CLI

From the repository root:

```bash
py -3 main.py
```

The CLI prints the available cards, then asks for exactly seven cards. You can enter card names or the numbered menu options separated by commas.

## Example Deck And Hand Input

The included sample deck is `data/sample_deck.txt`:

```text
9 Forest
8 Mountain
4 Llanowar Elves
3 Giant Growth
3 Shock
4 Goblin Piker
3 Centaur Courser
3 Volcanic Dragon
3 Colossal Dreadmaw
```

Example hand input by card name:

```text
Forest, Mountain, Llanowar Elves, Goblin Piker, Giant Growth, Centaur Courser, Colossal Dreadmaw
```

Equivalent input can also use menu numbers, such as:

```text
1, 1, 3, 5, 6, 7, 8
```

## Example Output Summary

For a functional 2-land hand with `Llanowar Elves`, the CLI reports a recommendation and supporting details like:

```text
Recommendation: KEEP
Keep Confidence:
High
Deck-relative percentile: 82.4%
Hand Quality: Premium opener for this deck

HAND MATH REPORT
Lands in hand: 2
Land Drop Probabilities (Natural Draws):
- Hit 3rd land by Turn 3: Play ...% | Draw ...%

Generic Land-Count Access by Curve Turn:
These probabilities check whether you can reach enough total mana by the target turn. They ignore color requirements.

Color-Aware Card Access by Curve Turn:
* Combined (bottleneck estimate): reports the limiting access value.

Card Access Timeline: On Curve / +1 / +2:
Modifier-Adjusted Card Access by Curve Turn:
```

Percentiles and probabilities depend on the exact hand and deck state.

## Key Features

* **Natural land-drop probabilities:** Uses hypergeometric math to estimate hitting the 3rd, 4th, and 5th land drops on the play and on the draw.
* **Color-aware card access:** Separates total land access from required color access for each spell.
* **Colored pip requirements:** Supports single- and double-pip requirements such as `R`, `G`, `RR`, and `GG` through card metadata.
* **Active/inactive mana modifiers:** Labels mana support cards as active only when they are actually castable from the current hand.
* **Modifier-adjusted access:** Shows card access with active `Llanowar Elves`-style mana creatures included.
* **On curve / +1 / +2 timeline:** Reports each spell's access on its curve turn, one turn late, and two turns late.
* **Deck-relative percentile:** Compares the hand score against simulated opening hands from the same deck.

## Model Assumptions And Limitations

* **Play/draw timing:** Natural land-drop math assumes the player sees `turn - 1` draw steps on the play and `turn` draw steps on the draw.
* **Generic land-count access:** This report checks whether you can reach enough total mana by the target turn. It ignores color requirements.
* **Active modifiers:** Mana modifiers only improve access when they are castable with the current hand's available colors and mana.
* **Llanowar Elves survival:** Modifier-adjusted card access assumes active `Llanowar Elves`-style mana creatures survive long enough to produce mana.
* **Combined bottleneck estimate:** `Combined (bottleneck estimate)` is not a full joint probability. It reports the more limiting of land access and color access.
* **Layered modifiers:** Layered mana access shows independent comparisons against natural draws, not one fully stacked cumulative model.
* **Current modifier-adjusted scope:** Modifier-adjusted card access currently models active `Llanowar Elves`-style mana creatures. Other modifier types are listed separately and may be modeled in future versions.
* **Sample metadata:** The built-in card metadata is mock/test metadata for the sample deck, not a full Scryfall integration.

For deeper design notes, see `docs/hand_model.md`.

## How To Run Tests

Run the unit test suite from the repository root:

```bash
py -3 -m unittest tests/test_coach.py
```
