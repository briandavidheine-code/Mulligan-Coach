# Mulligan Coach Demo Script

Target length: 5 minutes or less.

## 0:00-0:35 - Problem

Limited mulligan decisions are hard because a hand can look playable while hiding mana, color, curve, or card-access problems. Mulligan Coach gives a grounded second opinion for a seven-card opening hand, not a perfect oracle.

## 0:35-1:05 - Why Agent

The player problem is conversational: "Should I keep this on the draw?" The agent layer lets a user ask in natural language, while the deterministic evaluator remains the source of truth for recommendations and numbers.

## 1:05-1:45 - Architecture

Show the flow:

`User request -> Gemini runner -> Agent Skill/tool bridge -> deterministic evaluator -> coaching response -> trajectory log`

Call out:

- `skills/mulligan-eval/SKILL.md` defines when and how the evaluator is used.
- `agent_runner.py` handles Gemini planning and explanation.
- `main.py` and the evaluator logic provide the hand math.
- `logs/agent_trajectory.jsonl` records the run locally.

## 1:45-3:20 - Live Demo Command

First show the deterministic CLI:

```bash
py -3 main.py
```

Enter a seven-card hand by numbers or names.

Then show verbose mode:

```bash
py -3 main.py --verbose
```

Run the agent with a natural-language request:

```bash
py -3 agent_runner.py --ask "Using data/demo_msh_deck.txt, should I keep hand 1,2,3,4,5,6,7 on the draw?"
```

Point out that Gemini explains the evaluator output; it does not create the probabilities itself.

## 3:20-4:15 - Tests And Guardrails

Run:

```bash
py -3 -m unittest discover -s tests -p "test*.py"
```

Mention guardrails:

- API keys come only from `GOOGLE_API_KEY` or `GEMINI_API_KEY`.
- The LLM must not invent probabilities, confidence labels, or recommendations.
- Tool output is the source of truth.
- Trajectory logs are local JSONL files and ignored by git.
- The no-key path fails gracefully for the Gemini step.

## 4:15-5:00 - Limitations And Future Work

Limitations:

- Opening-hand evaluation only, not full gameplay.
- London mulligan bottom-card choices are not modeled.
- Audited card-role tags are not wired into live recommendation math yet.
- Sealed analyzer work is separate from the current agent loop.
- MCP is a future integration idea, not implemented in this submission.

Future work:

- Connect audited role tags safely.
- Add bottom-card recommendations.
- Support custom evaluator deck imports.
- Add an optional MCP wrapper around the deterministic evaluator.
