# Mulligan Coach

A beginner-friendly Magic: The Gathering Limited (40-card deck) opening hand evaluator command-line application written in Python.

## Overview
Evaluating whether to keep or mulligan an opening hand is one of the most critical decisions in Magic: The Gathering. This tool guides beginners by analyzing their 7-card opening hands using rule-based Limited heuristics.

## Project Structure
```
mulligan-coach/
│
├── main.py                # Main CLI entry point
├── README.md              # User documentation
├── requirements.txt       # Project dependencies
│
├── data/
│   └── sample_deck.txt    # 40-card sample deck list (Red-Green archetype)
│
├── skills/
│   ├── parse_deck.py      # Parses deck list and houses minimal card metadata
│   ├── evaluate_hand.py   # Opening hand evaluation heuristics
│   └── probability.py     # Placeholder for future hypergeometric/Monte Carlo math
│
└── tests/
    └── test_coach.py      # Suite of unit tests for parser and heuristics
```

## Setup & Running the Application

### Prerequisites
Make sure you have Python 3 installed.

### Installation
1. Clone or navigate to the repository directory.
2. (Optional) Install development dependencies:
   ```bash
   py -3 -m pip install -r requirements.txt
   ```

### Run the CLI
Start the application from the root folder:
```bash
py -3 main.py
```

### Run the Tests
To run the automated tests:
```bash
py -3 -m unittest tests/test_coach.py
```

---

## How the Evaluation Heuristics Work (Version 1)

The coach analyzes the 7 selected cards in your opening hand using the following simplified Magic: The Gathering Limited rules of thumb:

### 1. Land Count Check
* **0 Lands or 7 Lands**: Automatically recommended as **MULLIGAN** (unplayable hands).
* **1 Land**: Recommended as **MULLIGAN** unless the hand includes at least one castable 1-mana play (e.g., `Llanowar Elves`), in which case it is evaluated as **CLOSE** (highly risky, but playable if you draw lands).
* **5 Lands**: Evaluated as **CLOSE** (risk of flooding out) if you have castable spells to interact with the board, or **MULLIGAN** if your spells are uncastable/expensive.
* **6 Lands**: Recommended as **MULLIGAN** unless you have a castable early play, in which case it is marked as **CLOSE** (highly flood-prone).
* **2, 3, or 4 Lands**: The sweet spot for MTG Limited. Evaluated as **KEEP** or **CLOSE** based on the spell castability and mana curve.

### 2. Color Availability & Castability
* **Color Identity**: Matches the lands in your hand against the color requirements of the spells.
* **Castable early plays**: Checks if you can cast any spell with a mana value (CMC) of 2 or less using the lands currently in your hand.
* **Mana bottleneck**: Checks if you have the lands of the right colors but not enough total lands in hand to cast a given spell.

### 3. Mana Curve Concerns
* **Expensive Spells**: Flags a risk if you have 3 or more spells in hand with a mana value of 4 or higher (e.g., `Volcanic Dragon` or `Colossal Dreadmaw`).
* **No Early Action**: Flags a risk if you have no castable spells with a mana value of 2 or less.

## Model Assumptions and Limitations

* **Play/draw timing:** Natural land-drop math assumes the player sees `turn - 1` draw steps on the play and `turn` draw steps on the draw.
* **Generic land-count access:** This report checks whether you can reach enough total mana by the target turn. It ignores color requirements.
* **Active modifiers:** Mana modifiers only improve access when they are castable with the current hand's available colors and mana.
* **Llanowar Elves survival:** Modifier-adjusted card access assumes active `Llanowar Elves`-style mana creatures survive long enough to produce mana.
* **Combined bottleneck estimate:** `Combined (bottleneck estimate)` is not a full joint probability. It reports the more limiting of land access and color access.
* **Layered modifiers:** Layered mana access shows independent comparisons against natural draws, not one fully stacked cumulative model.
* **Sample metadata:** The built-in card metadata is mock/test metadata for the sample deck, not a full Scryfall integration.
