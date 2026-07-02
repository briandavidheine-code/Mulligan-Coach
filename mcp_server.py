"""MCP server wrapper around the deterministic Mulligan Coach evaluator.

This exposes the same tool the Gemini agent runner uses, but over the Model
Context Protocol so any MCP-capable client (Claude Desktop, Claude Code,
Gemini CLI, custom hosts) can call it. The server is a thin bridge: it never
computes probabilities or recommendations itself — every number comes from
the tested engine invoked through the existing skill script, preserving the
project guardrail that the LLM owns language and the engine owns math.

Run with:

    py -3 mcp_server.py

Then register it in an MCP client as a stdio server, e.g. for Claude Code:

    claude mcp add mulligan-coach -- py -3 /path/to/mcp_server.py

Requires the optional `mcp` package (see requirements.txt).
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # pragma: no cover - exercised only without the extra dep
    print(
        "The 'mcp' package is not installed. Install it with:\n"
        "  py -3 -m pip install mcp",
        file=sys.stderr,
    )
    raise SystemExit(1)

# Reuse the exact same tool bridge and trajectory logging as agent_runner so
# MCP calls are audited identically to Gemini agent calls.
from agent_runner import DEFAULT_LOG_PATH, append_trajectory, run_evaluator_tool

from datetime import datetime, timezone

REPO_ROOT = Path(__file__).resolve().parent

mcp = FastMCP("mulligan-coach")


@mcp.tool()
def evaluate_opening_hand(deck_file: str, hand: str) -> str:
    """Evaluate an MTG Limited opening hand with the deterministic engine.

    Args:
        deck_file: Path to a decklist file relative to the repo root,
            e.g. "data/sample_deck.txt" or "data/demo_msh_deck.txt".
        hand: Seven cards as names or deck numbers, optionally prefixed with
            "p"/"play" or "d"/"draw", e.g.
            "p Forest, Mountain, Llanowar Elves, Shock, Centaur Courser,
            Colossal Dreadmaw, Volcanic Dragon".

    Returns:
        The engine's full report: recommendation, confidence, deck-relative
        percentile, and card-access details. All numbers are deterministic
        tool output; the calling model must not invent or alter them.
    """
    tool_output = run_evaluator_tool(deck_file, hand)
    # Log the call with the same trajectory format as agent_runner.py so
    # MCP-originated evaluations remain inspectable after the fact.
    append_trajectory(
        DEFAULT_LOG_PATH,
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_request": "(mcp) evaluate_opening_hand",
            "parsed_deck_file": deck_file,
            "parsed_hand": hand,
            "tool_called": "mulligan_evaluation",
            "tool_input": {"deck_file": deck_file, "hand": hand},
            "tool_output_summary": tool_output["summary"],
            "final_response": None,
        },
    )
    if tool_output["returncode"] != 0:
        return "The deterministic evaluator failed:\n" + (
            tool_output["stderr"] or tool_output["stdout"]
        )
    return tool_output["stdout"].strip()


if __name__ == "__main__":
    mcp.run()
