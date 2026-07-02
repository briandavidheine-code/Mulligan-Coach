# Mulligan Coach

Mulligan Coach is a Python command-line tool for evaluating Magic: The Gathering Limited opening hands. It is a live-draw-centered mulligan coach: it asks whether the current hand functions, what meaningful draws improve it by Turn 3, and whether the hand is better than taking the next hand size.

The project is built for a capstone demo: the evaluator is small enough to inspect, the output has both compact and detailed modes, and the data pipeline demonstrates how real card data can be imported, normalized, tagged, and audited. It is designed for borderline decisions, not perfect card-level MTG understanding.

## Capstone Agent Architecture

Mulligan Coach also includes a minimal agent layer documented in [docs/agent_design.md](docs/agent_design.md), with final submission notes in [docs/capstone_writeup.md](docs/capstone_writeup.md) and [docs/demo_script.md](docs/demo_script.md). The capstone architecture demonstrates:

- Agent Skill usage through `skills/mulligan-eval/SKILL.md`.
- A Gemini-backed agent/tool loop in `agent_runner.py`.
- Security guardrails and runtime trajectory logging.
- A deployable local CLI/public repo shape.
- An implemented MCP stdio server that exposes the deterministic evaluator as a tool.

## Project Purpose

Limited mulligan decisions are hard because a hand can look playable while still hiding important problems:

- missing early land drops
- missing a required color
- needing double-color mana such as `GG` or `RR`
- relying on a mana creature that cannot currently be cast
- keeping too many expensive cards

Mulligan Coach turns those risks into a clear report and recommendation. The model treats missing color as a spectrum: a hand with some working plays is different from a hand that cannot play Magic at all. It also separates functionality from card quality, so expensive or narrow cards are not counted as live draws just because they are in the deck.

The recommendation compares the hand against the next random hand size. For example, a seven-card hand is judged against a random six, a six-card hand against a random five, and a five-card hand against a random four. Every mulligan lowers the standard for what counts as keepable.

## Run The Evaluator

From the repository root, run compact mode:

```bash
py -3 main.py
```

Run one compact saved-hand example:

```bash
py -3 main.py --hand "p Forest, Mountain, Llanowar Elves, Goblin Piker, Giant Growth, Centaur Courser, Colossal Dreadmaw"
```

Run one verbose saved-hand example with the detailed HAND MATH REPORT:

```bash
py -3 main.py --verbose --hand "d Mountain, Mountain, Llanowar Elves, Shock, Centaur Courser, Colossal Dreadmaw, Volcanic Dragon"
```

The CLI accepts seven cards as menu numbers or card names:

```text
1,2,3,4,5,6,7
Forest, Mountain, Llanowar Elves, Shock, Centaur Courser, Colossal Dreadmaw, Volcanic Dragon
```

Optional play/draw prefixes control compact probability output:

```text
p 1,2,3,4,5,6,7
d 1,2,3,4,5,6,7
```

- `p` shows play-side compact odds.
- `d` shows draw-side compact odds.
- no prefix shows both play and draw odds.

## Run Tests

```bash
py -3 -m unittest discover -s tests -p "test*.py"
```

## Run The MCP Server

`mcp_server.py` exposes `evaluate_opening_hand` over stdio for MCP-compatible clients:

```bash
py -3 mcp_server.py
```

MCP calls relay deterministic evaluator output from the same local engine used by the CLI and agent bridge. The MCP layer does not invent recommendations, probabilities, confidence labels, or access numbers.

## Card Data Importer

The evaluator currently uses the sample deck and its local metadata. The importer is a separate audited data layer for collecting and reviewing richer card information.

Common importer commands:

```bash
py -3 card_data_importer.py
py -3 card_data_importer.py --fetch-scryfall msh
py -3 card_data_importer.py --process-metadata
py -3 card_data_importer.py --combine-card-data
py -3 card_data_importer.py --audit-combined-data
py -3 card_data_importer.py --lookup-card "The Mind Stone"
py -3 card_data_importer.py --tag-card-roles
py -3 card_data_importer.py --export-tagged-csv
py -3 card_data_importer.py --export-role-audit
```

Generated data files:

- `data/card_stats.csv`: local 17Lands card statistics input.
- `data/card_metadata.json`: fetched Scryfall metadata.
- `data/processed_cards.json`: normalized card records used by the importer.
- `data/combined_cards.json`: joined 17Lands and Scryfall card database.
- `data/tagged_cards.json`: combined cards with conservative role tags and role details.
- `data/tagged_cards.csv`: compact tagged-card export.
- `data/tagged_cards_wide.csv`: one-row-per-card CSV with tag columns.
- `data/tagged_cards_by_tag.csv`: tag-focused CSV for review.
- `data/role_audit_report.md`: human-readable role audit report.

## Current Limitations

- The tool evaluates opening-hand functionality and meaningful live draws, not full gameplay.
- It does not claim perfect card-level MTG understanding or matchup-aware strategy.
- London mulligan bottom-card decisions are not modeled.
- Active `Llanowar Elves`-style mana access assumes the creature survives.
- Combined bottleneck estimates are explanatory summaries, not exact joint probabilities.
- Role tags are audited data only; they are not wired into mulligan probability math yet.

## Future Work

- Connect audited role tags to the evaluator in a controlled way.
- Expand modifier modeling beyond the current sample-deck cases.
- Add London mulligan bottom-card recommendations.
- Support custom deck imports for the evaluator.
- Add more integration tests around importer outputs and role audits.
