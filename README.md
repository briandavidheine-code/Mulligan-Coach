# Mulligan Coach

Mulligan Coach is a beginner-friendly Python CLI for evaluating Magic: The Gathering Limited opening hands. It uses a small sample red-green deck, accepts a seven-card opener, and explains whether the hand looks like a keep or mulligan.

The tool is designed for capstone demonstration: the logic is visible, testable, and focused on practical opening-hand questions like mana, colors, curve, and early access to key cards.

## Project Purpose

Limited mulligan decisions are difficult because a hand can look playable while still hiding important risks:

- not drawing the next land on time
- missing a required color
- having double-pip cards without enough sources
- relying on a mana creature that is not currently castable
- keeping a hand with too much expensive top end

Mulligan Coach makes those risks explicit. It evaluates opening-hand functionality and summarizes the main reasons behind the recommendation.

Important limitation: this project does not fully solve London mulligan bottom-card decisions yet.

## How To Run

From the repository root:

```bash
py -3 main.py
```

This runs the default compact report.

To see the full detailed math/debug report:

```bash
py -3 main.py --verbose
```

To run the tests:

```bash
py -3 -m unittest tests/test_coach.py
```

## Example Hand Input

The CLI prints the available cards with menu numbers. You can enter either card numbers or card names.

Number input:

```text
1, 2, 3, 4, 5, 6, 7
```

Card-name input:

```text
Forest, Mountain, Llanowar Elves, Shock, Centaur Courser, Colossal Dreadmaw, Volcanic Dragon
```

You can also add an optional play/draw prefix:

```text
p 1, 2, 3, 4, 5, 6, 7
d 1, 2, 3, 4, 5, 6, 7
p: 1, 2, 3, 4, 5, 6, 7
d: 1, 2, 3, 4, 5, 6, 7
```

- `p` means on the play, so compact mode shows only play-side probabilities.
- `d` means on the draw, so compact mode shows only draw-side probabilities.
- no prefix shows both play and draw probabilities.

## Compact Vs Verbose

Compact mode is the default. It focuses on the information most useful during a game:

- keep or mulligan recommendation
- confidence
- deck-relative percentile
- mana modifiers, active or inactive
- main bottlenecks
- key access problems

Verbose mode keeps the full `HAND MATH REPORT`. It is intended for debugging, review, and explaining the model in more detail. It includes the detailed land-drop probabilities, generic land-count access, color-aware access, modifier-adjusted access, and on-curve / +1 / +2 timelines.

## What The Tool Evaluates

Mulligan Coach currently evaluates:

- natural land-drop probabilities
- color-aware card access
- colored pip requirements such as `G`, `R`, `GG`, and `RR`
- active and inactive mana modifiers
- modifier-adjusted access for active `Llanowar Elves`-style mana creatures
- on-curve, one-turn-late, and two-turn-late card access
- deck-relative hand percentile for the sample deck

## Limitations

- The tool evaluates opening-hand functionality, not full game play.
- It does not fully solve London mulligan bottom-card decisions yet.
- The sample card metadata is mock/test metadata, not full Scryfall integration.
- Modifier-adjusted access currently models active `Llanowar Elves`-style mana creatures.
- Active `Llanowar Elves` calculations assume the Elf survives.
- Combined bottleneck estimates are not exact joint probabilities; they report the more limiting of land access and color access.
- Layered modifier comparisons are shown independently rather than as one fully stacked cumulative model.

## Capstone Summary

Mulligan Coach demonstrates a practical CLI application with parsing, probability helpers, recommendation logic, compact user-facing output, verbose diagnostic output, and unit tests. It turns a subjective Limited mulligan decision into a clear report about mana, colors, curve, and card access.
