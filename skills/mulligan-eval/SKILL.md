---
name: mulligan-eval
description: Deterministically evaluate a Magic: The Gathering Limited opening hand with the existing Mulligan Coach engine.
---

when to use:
- Use this skill when a user provides a 40-card Limited deck and a 7-card opening hand and wants a keep, mulligan, or close recommendation.
- Use this skill when the hand is written as card names or as numbered selections from a decklist.
- Use this skill when the user includes an optional play/draw prefix such as `p`, `play`, `d`, or `draw` in the hand prompt.
- Do not use this skill for sealed-pool construction, draft pick ordering, MCP integration, or LLM-authored strategic decisions.

input format examples:

```bash
py -3 skills/mulligan-eval/scripts/evaluate_hand.py --deck-file data/demo_msh_deck.txt --hand "p 1, 2, 3, 4, 5, 8, 12"
```

```bash
py -3 skills/mulligan-eval/scripts/evaluate_hand.py --deck-file data/sample_deck.txt --hand "draw Forest, Mountain, Llanowar Elves, Goblin Piker, Giant Growth, Centaur Courser, Colossal Dreadmaw"
```

what the script does:
- Loads the requested deck file through the existing Mulligan Coach deck parser.
- Evaluates the requested hand through the existing Mulligan Coach saved-hand CLI path.
- Preserves the engine's deterministic handling of numbered deck selections and play/draw prefixes.
- Prints the engine's recommendation, confidence, deck-relative percentile, compact math report, and relevant card-access details.

guardrail:
- All probabilities, statistics, card access calculations, hand scores, confidence labels, and recommendations are delegated to the existing tested Mulligan Coach engine.
- The model using this skill should explain the engine's reported result in plain language, not invent numbers, alter probability math, or override the deterministic recommendation.
- WS1 is only a deterministic bridge to the engine. It is not an autonomous agent decision-maker.
