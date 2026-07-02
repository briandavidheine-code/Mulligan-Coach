# Mulligan Coach

## A Local Agent For Explainable Magic: The Gathering Limited Mulligan Decisions

Selected track: **Agents for Good**

Mulligan Coach fits this track because it uses an agent to make a complex decision more explainable, accessible, and auditable for players who are learning to reason about Limited gameplay.

## Problem

Magic: The Gathering Limited players make mulligan decisions under pressure. A seven-card hand can look appealing because it has recognizable spells, but still be fragile because it misses early land drops, cannot produce the right colors on time, relies on an uncastable mana creature, or starts with too many expensive cards. Newer players often struggle to name those risks, while experienced players still benefit from a consistent second opinion.

Mulligan Coach addresses that problem by turning an opening hand into grounded, inspectable coaching. It does not try to play a whole game of Magic or act as a perfect mulligan oracle. It focuses on the narrow decision where explainability matters: should this opening seven be kept, mulliganed, or treated as close?

## Why An Agent

The project uses an agent because the user-facing problem is naturally conversational. A player should be able to ask, "Should I keep this hand on the draw?" and receive a concise explanation, not just raw probability output. At the same time, mulligan advice should not be invented by a language model.

Mulligan Coach separates those responsibilities. The Gemini-backed agent owns language understanding, tool routing, and explanation. The deterministic evaluator owns recommendations, probabilities, confidence labels, and hand-math details. This makes the agent useful while keeping the numerical claims tied to tested local code.

## Solution And Architecture

Mulligan Coach is a local Python command-line project with a small agent layer wrapped around an existing deterministic evaluator.

Core flow:

`User natural language -> Gemini agent runner -> mulligan evaluation tool -> deterministic engine -> grounded coaching response -> trajectory log`

Key components:

- `main.py`: the local CLI evaluator for compact and verbose hand reports.
- `skills/mulligan-eval/SKILL.md`: the Agent Skill that documents how the evaluator should be used.
- `skills/mulligan-eval/scripts/evaluate_hand.py`: the bridge that lets the agent call the existing evaluator non-interactively.
- `agent_runner.py`: the Gemini-backed runner that plans the tool call, executes the evaluator, and asks Gemini to explain the deterministic output.
- `mcp_server.py`: the MCP stdio server that exposes `evaluate_opening_hand` for MCP-compatible clients.
- `logs/agent_trajectory.jsonl`: the local runtime trace for inspecting what happened during an agent run.

The architecture is intentionally modest. The agent is not a replacement for the evaluator; it is a language and orchestration layer on top of it. That choice keeps the capstone demo easy to inspect and safer to trust.

## Core Concepts Demonstrated

### Agent Skill

The checked-in `mulligan-eval` skill defines the agent's domain boundary: Magic: The Gathering Limited opening-hand evaluation using a deck file and a seven-card hand. It also states the key guardrail: all recommendations and numeric claims must come from the deterministic engine.

### Gemini-Backed Agent/Tool Loop

When a Gemini API key is configured through `GOOGLE_API_KEY` or `GEMINI_API_KEY`, the runner uses Gemini for planning and explanation. Gemini chooses the evaluator tool input from the user's natural-language request, the local bridge runs the evaluator, and Gemini then turns the tool output into coaching language. The tests also cover a graceful no-key path so the project remains usable as a local artifact.

### Security, Guardrails, And Trajectory Logging

The project keeps secrets out of the repository by reading API keys only from environment variables. The LLM is not allowed to invent probabilities, recommendations, confidence labels, or access percentages. Runtime trajectories are written as local JSONL logs and ignored by git, giving the demo an auditable record without committing user sessions or credentials.

### MCP Integration

The project includes an implemented MCP server in `mcp_server.py`. It exposes one tool, `evaluate_opening_hand`, over stdio so MCP-compatible clients can call the same deterministic evaluator used by the CLI and agent bridge. MCP responses relay evaluator output and follow the same guardrail: the integration layer does not invent numbers, recommendations, confidence labels, or access percentages.

### Deployable Local CLI And Public Repo Shape

The project can be run with standard Python commands from the repository root. The deterministic evaluator, agent runner, tests, docs, sample data, and Agent Skill live together in a public-repo-friendly layout. The result is not a hosted product, but it is a reproducible local agent demo that another reviewer can clone, inspect, and run.

## Demo Flow

The demo starts with the problem: opening hands are hard to judge because surface-level card quality can hide mana and curve risks. Then it shows the deterministic evaluator in compact mode with:

```bash
py -3 main.py
```

Next, the demo runs verbose mode to show the detailed HAND MATH REPORT:

```bash
py -3 main.py --verbose
```

After that, the demo shows the agent layer with a natural-language request:

```bash
py -3 agent_runner.py --ask "Using data/demo_msh_deck.txt, should I keep hand 1,2,3,4,5,6,7 on the draw?"
```

The implemented MCP server can also be launched for MCP-compatible clients:

```bash
py -3 mcp_server.py
```

Finally, the demo points to tests and guardrails:

```bash
py -3 -m unittest discover -s tests -p "test*.py"
```

The demo should emphasize that the agent's explanation is grounded in tool output and that a trajectory log is produced for inspection.

## Tests

The submission includes a unittest suite that can be run from the repository root:

```bash
py -3 -m unittest discover -s tests -p "test*.py"
```

The tests cover the existing evaluator behavior, agent-runner parsing and graceful no-key handling, mocked Gemini tool-loop behavior, and guardrail-oriented expectations around deterministic tool output. They are not a proof that every Magic hand is evaluated perfectly, but they protect the implemented local behavior from regression.

## AI-Assisted Build Journey

This project was built incrementally with AI assistance across several workstreams. The deterministic evaluator came first, including hand parsing, probability summaries, compact output, and verbose reports. Later work added a card-data importer and conservative role-tagging audit layer, while deliberately keeping those audited tags out of the live recommendation math until they are ready.

The agent workstream added a narrow Agent Skill, a tool bridge, a Gemini-backed runner, trajectory logging, and a small MCP stdio server. AI assistance was most useful for keeping the project organized: turning vague capstone goals into testable slices, drafting docs, identifying guardrails, and checking that new integration behavior did not blur the line between generated explanation and deterministic math.

## Limitations

Mulligan Coach evaluates opening hands, not full games. It does not model opponent behavior, sideboarding, hidden information, or complete gameplay sequencing. London mulligan bottom-card decisions are not yet modeled. Some card roles are present in the importer audit data but are not connected to live probability calculations. The sealed analyzer is separate work and is not part of the current agent loop.

The agent also depends on structured inputs. It can help translate a natural-language question into a tool call, but the evaluator still needs a deck file and a seven-card hand. If required context is missing, the honest behavior is to ask for clarification or return the available deterministic output rather than guessing.

## Future Work

Future versions could connect audited role tags to the evaluator, add London mulligan bottom-card recommendations, support custom deck imports as a default workflow, add more MCP tools, support richer multi-tool planning, expand client integrations, and broaden test coverage for multi-turn clarification.
