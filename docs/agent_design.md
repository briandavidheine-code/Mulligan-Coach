# Mulligan Coach Agent Design

## Project Purpose

Mulligan Coach helps Magic: The Gathering Limited players evaluate seven-card opening hands. It explains whether a hand is a likely keep, mulligan, or close decision by grounding the answer in mana count, color access, curve, card access, and deck-relative hand quality.

The capstone goal is not just to produce a recommendation. It is to show a local, inspectable agent system where natural-language coaching is layered on top of deterministic, tested game-analysis code.

## Why This Is An Agent Project

Mulligan Coach is now an agent project because the user can ask a natural-language mulligan question and the system can route that request through a tool loop:

1. The user describes the deck, play/draw context, and hand in plain English.
2. The Gemini-backed runner parses the request and decides whether to call the mulligan evaluation tool.
3. The deterministic evaluator runs the existing engine.
4. The agent explains the result in concise coaching language.
5. The run is logged as a readable trajectory.

The agent does not replace the evaluator. It wraps the evaluator with language understanding, tool use, explanation, and traceability.

## Architecture

```mermaid
flowchart TD
    A["User natural-language question"] --> B["Gemini agent runner<br/>agent_runner.py"]
    B --> C["Mulligan evaluation tool bridge<br/>skills/mulligan-eval/scripts/evaluate_hand.py"]
    C --> D["Deterministic Agent Skill<br/>skills/mulligan-eval/SKILL.md"]
    C --> E["Tested probability and recommendation engine"]
    E --> F["Tool output<br/>recommendation, confidence, probabilities, access issues"]
    F --> B
    B --> G["Grounded coaching response"]
    B --> H["Trajectory log<br/>logs/agent_trajectory.jsonl"]
    I["MCP-compatible client"] --> J["MCP stdio server<br/>mcp_server.py"]
    J --> E
```

Core flow:

`User natural language -> Gemini agent runner -> deterministic mulligan evaluation skill/tool -> tested probability engine -> grounded coaching response`

## Key Components

### Agent Skill

The Agent Skill lives at:

`skills/mulligan-eval/SKILL.md`

It documents when and how to use the deterministic opening-hand evaluator. The skill is intentionally narrow: it evaluates a deck file and seven-card hand, then returns the existing Mulligan Coach output.

### Agent Runner

The runner lives at:

`agent_runner.py`

It provides the minimal WS2 agent layer. When a Gemini API key is configured, it makes a real LLM call for planning, calls the evaluator tool, then makes a second LLM call to explain the deterministic output. When no API key is configured, it fails gracefully for the LLM portion and can still surface deterministic evaluator output when the deck and hand are parseable.

### Tool/Evaluator Bridge

The bridge lives at:

`skills/mulligan-eval/scripts/evaluate_hand.py`

It is a thin adapter to the existing Mulligan Coach CLI path. It normalizes full play/draw words into the evaluator's existing `p`/`d` input format, then delegates to the checked-in engine.

### MCP Server

The MCP server lives at:

`mcp_server.py`

It is an optional implemented integration layer for MCP-compatible clients. The server exposes one tool, `evaluate_opening_hand`, over stdio and delegates to the same deterministic evaluator used by the CLI and agent bridge. MCP tool calls relay evaluator output; they do not invent probabilities, recommendations, confidence labels, or access percentages.

## Guardrail Principle

The LLM owns language and coaching. The engine owns all numbers.

Every probability, percentile, recommendation, confidence label, and access percentage must come from deterministic tool output. The LLM must never invent probabilities, statistics, confidence labels, or access percentages. If required inputs are missing or ambiguous, the agent should ask for clarification rather than guessing.

This separation keeps the agent useful without letting generated text drift away from the tested evaluator.

## API Key Handling

The runner reads Gemini credentials from environment variables only:

- `GOOGLE_API_KEY`
- `GEMINI_API_KEY`

Secrets are never hardcoded. If neither variable is configured, the runner reports that the Gemini planning/explanation step is unavailable. If the user request still contains enough information to run the deterministic evaluator, the runner can call the evaluator and show the grounded result while explaining that the LLM layer was skipped.

## Trajectory Logging

Runtime trajectories are written to:

`logs/agent_trajectory.jsonl`

Each JSONL entry records:

- timestamp
- user request
- parsed deck file
- parsed hand
- tool called
- tool input
- tool output summary
- final response

The log is generated at runtime and ignored by git via `logs/*.jsonl`. It is meant for local inspection, debugging, and capstone demonstration, not for storing secrets or committing user sessions.

## Security And Guardrails

Mulligan Coach is local-first. The deterministic evaluator runs locally against repo data and does not require network access.

Security posture:

- No hardcoded API keys or secrets.
- Gemini API keys are read only from environment variables.
- Deterministic math and recommendation logic remain the source of truth.
- Tool output is the only source for numerical claims in agent responses.
- MCP output relays deterministic evaluator results instead of generating new numerical claims.
- Runtime trajectory logs are ignored by git.
- The importer network policy is Scryfall-only for card metadata fetches.
- Role tagging and role audit reports are designed for human review before data is trusted or connected to gameplay decisions.

## Limitations

- Advice is heuristic coaching, not perfect strategic truth.
- The system evaluates opening-hand functionality, not full gameplay.
- It does not parse live game state.
- It does not yet provide a sealed deck optimizer.
- The sealed analyzer is separate work and is not part of the current agent loop.

## Future Work

- Polish response style and coaching tone.
- Integrate sealed analyzer work when ready.
- Add a game tracker for live draw/play sequencing.
- Add more MCP tools and client integrations.
- Support richer multi-tool planning.
- Expand eval coverage for multi-turn agent behavior and clarification flows.
