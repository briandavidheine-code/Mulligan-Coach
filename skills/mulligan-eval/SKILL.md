---
name: mulligan-eval
description: Evaluate MTG Limited opening hands with the existing deterministic Mulligan Coach engine. Use when a user asks for keep/mulligan/close guidance, deck-relative hand math, land-drop chances, color access, or explanation of an opening hand using a deck file and seven-card hand input.
---

# Mulligan Eval

## When To Use

Use this skill for Magic: The Gathering Limited opening-hand evaluation when the user provides, or can point to, a deck file and a seven-card hand. This skill is for deterministic WS1 hand evaluation only. Do not claim autonomous agent behavior or LLM decision-making from this skill.

## Input Format

Use the bundled script with a deck file and a hand string:

```bash
py -3 skills/mulligan-eval/scripts/evaluate_hand.py --deck-file data/demo_msh_deck.txt --hand "p 1, 2, 3, 4, 5, 8, 12"
```

The hand string may use card numbers from the deck display, exact card names, or a mix separated by commas:

```bash
py -3 skills/mulligan-eval/scripts/evaluate_hand.py --deck-file data/demo_msh_deck.txt --hand "draw Plains, Island, Shock, Goblin Piker, Forest, Giant Growth, Centaur Courser"
```

Play/draw may be prefixed as `p`, `play`, `d`, or `draw`. If no prefix is supplied, evaluate the hand without a play/draw label.

## What The Script Does

Run `scripts/evaluate_hand.py` to invoke the project's existing non-interactive Mulligan Coach CLI path. The script forwards arguments to the checked-in application entry point, which loads the deck, parses the hand, evaluates the opening hand, and prints the deterministic recommendation and math report.

## Guardrails

All recommendations, probabilities, statistics, percentile calculations, land-drop chances, and color-access math must be delegated to the existing tested Mulligan Coach engine. Do not recalculate, estimate, or invent numbers in model text.

Explain the engine's output in plain language for the user. If a requested number is not present in the script output, say that the current WS1 bridge does not expose it rather than fabricating it.
