# Capstone Summary

## Problem Statement

Magic: The Gathering Limited players often need to decide whether an opening hand is keepable with incomplete information. The decision depends on land count, color access, curve, and whether early cards actually help the hand function.

## What The Tool Does

Mulligan Coach accepts a seven-card opening hand from a sample Limited deck and returns a keep/mulligan recommendation. Compact mode gives a quick game-facing summary, while verbose mode prints the detailed HAND MATH REPORT for review and explanation.

It supports play/draw-specific compact odds with `p` and `d` input prefixes.

## Why It Is Useful

The tool makes hidden risks visible. Instead of only saying that a hand is good or bad, it explains the main bottlenecks: land drops, color requirements, expensive cards, and active or inactive mana access.

## Data Pipeline Summary

The project includes a separate card data importer that can:

- load 17Lands card statistics
- fetch Scryfall metadata
- normalize card records
- combine statistics and metadata
- look up individual cards
- export JSON and CSV review files

Generated outputs live in `data/`, including `combined_cards.json`, `tagged_cards.json`, CSV exports, and `role_audit_report.md`.

## Role Tagging And Audit Summary

The role tagging layer conservatively labels cards with opening-hand-relevant roles such as mana dorks, mana rocks, land tutors, card draw, and smoothing effects. Mana source details distinguish scope, timing, restrictions, produced colors, and early mana access.

The audit report is intended for human review. Current audited status: Suspicious / Needs Review is 0, and Known Context / Future Tags is 2.

## Important Design Decision

The audited card tags are not yet wired into the evaluator math. This keeps the current recommendation logic stable while making the data layer ready for future integration.

## Demo Script Outline

1. Run `py -3 main.py` and enter a seven-card hand for compact output.
2. Run `py -3 main.py --verbose` to show the detailed HAND MATH REPORT.
3. Enter `p 1,2,3,4,5,6,7` and `d 1,2,3,4,5,6,7` to show play/draw prefixes.
4. Run `py -3 card_data_importer.py --lookup-card "The Mind Stone"` to demonstrate combined card lookup.
5. Open `data/role_audit_report.md` to show role tags and audit status.
6. Run `py -3 -m unittest tests/test_coach.py` to show the regression test suite.

## Limitations And Future Work

- The evaluator models opening hands, not full games.
- London mulligan bottom-card choices are future work.
- Role tags are audited but not yet used in probability math.
- Custom evaluator deck imports are not yet the default workflow.
- Future versions can connect audited tags to hand evaluation and expand integration tests.