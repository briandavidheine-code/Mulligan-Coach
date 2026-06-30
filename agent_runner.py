"""Minimal Gemini-backed WS2 runner for Mulligan Coach.

This file intentionally sits above the deterministic WS1 evaluator. It does
not compute recommendations or probabilities; it asks Gemini to choose the
tool call, invokes the existing evaluator bridge, then asks Gemini to explain
only what the tool returned.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_LOG_PATH = REPO_ROOT / "logs" / "agent_trajectory.jsonl"
DEFAULT_MODEL = "gemini-2.5-flash"

SYSTEM_INSTRUCTION = (
    "You are Mulligan Coach, an MTG Limited opening-hand coaching agent. "
    "You may explain Magic reasoning in natural language, but every probability, "
    "percentile, recommendation, confidence label, and access percentage must "
    "come from the deterministic tool output. Never invent statistics. If "
    "required inputs are missing or ambiguous, ask for clarification."
)


@dataclass
class ParsedRequest:
    deck_file: str | None
    hand: str | None


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ask the Gemini-backed Mulligan Coach agent.")
    parser.add_argument("--ask", required=True, help="Natural-language mulligan question.")
    parser.add_argument("--deck-file", help="Deck file to evaluate, overriding any deck path in --ask.")
    parser.add_argument("--model", default=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL))
    parser.add_argument("--log-path", default=str(DEFAULT_LOG_PATH))
    return parser.parse_args(argv)


def get_api_key() -> str | None:
    return os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")


def parse_request_locally(user_request: str, deck_file: str | None = None) -> ParsedRequest:
    if not deck_file:
        deck_match = re.search(r"(?P<deck>\S+\.txt)\b", user_request)
        deck_file = deck_match.group("deck") if deck_match else None

    hand = None
    hand_match = re.search(r"\b(?:I\s+have|my\s+hand\s+is)\s+(?P<hand>.+)", user_request, flags=re.IGNORECASE)
    if hand_match:
        hand = hand_match.group("hand").strip(" :")
        hand = re.sub(
            r"\s*[.?!]?\s*(?:what\s+do\s+you\s+think\??|keep\??|should\s+I\s+keep\??)\s*$",
            "",
            hand,
            flags=re.IGNORECASE,
        ).strip(" .?!:")

    play_draw = None
    if re.search(r"\bon\s+the\s+play\b", user_request, flags=re.IGNORECASE):
        play_draw = "p"
    elif re.search(r"\bon\s+the\s+draw\b", user_request, flags=re.IGNORECASE):
        play_draw = "d"

    if hand and play_draw and not re.match(r"^\s*(p|d|play|draw)\b", hand, flags=re.IGNORECASE):
        hand = f"{play_draw} {hand}"

    return ParsedRequest(deck_file=deck_file, hand=hand)


def extract_json_object(text: str) -> dict[str, Any] | None:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    try:
        value = json.loads(stripped)
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


class GeminiClient:
    def __init__(self, api_key: str, model: str) -> None:
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model

    def generate_text(self, prompt: str) -> str:
        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
        )
        return getattr(response, "text", "") or ""


def build_tool_plan(client: GeminiClient, user_request: str, local_parse: ParsedRequest) -> dict[str, Any]:
    prompt = f"""{SYSTEM_INSTRUCTION}

Decide whether the mulligan_evaluation tool should be called.
Return only JSON with this shape:
{{
  "tool": "mulligan_evaluation",
  "deck_file": "path or null",
  "hand": "play/draw prefix plus seven cards/numbers, or null",
  "clarification": "question if missing inputs, otherwise null"
}}

Local parser hint:
deck_file={local_parse.deck_file!r}
hand={local_parse.hand!r}

User request:
{user_request}
"""
    raw_plan = client.generate_text(prompt)
    plan = extract_json_object(raw_plan) or {}
    if local_parse.deck_file:
        plan["deck_file"] = local_parse.deck_file
    if not plan.get("hand"):
        plan["hand"] = local_parse.hand
    if not plan.get("tool"):
        plan["tool"] = "mulligan_evaluation"
    return plan


def run_evaluator_tool(deck_file: str, hand: str) -> dict[str, Any]:
    script_path = REPO_ROOT / "skills" / "mulligan-eval" / "scripts" / "evaluate_hand.py"
    command = [
        sys.executable,
        str(script_path),
        "--deck-file",
        deck_file,
        "--hand",
        hand,
    ]
    completed = subprocess.run(
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "tool": "mulligan_evaluation",
        "command": command,
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "summary": summarize_tool_output(completed.stdout, completed.stderr, completed.returncode),
    }


def summarize_tool_output(stdout: str, stderr: str, returncode: int) -> dict[str, Any]:
    summary: dict[str, Any] = {"returncode": returncode}
    for label, pattern in {
        "recommendation": r"Recommendation:\s*([A-Z]+)",
        "confidence": r"Keep Confidence:\s*\n([A-Za-z]+)",
        "percentile": r"Deck-relative percentile:\s*([^\n]+)",
    }.items():
        match = re.search(pattern, stdout)
        if match:
            summary[label] = match.group(1).strip()

    access_lines = [
        line.strip()[2:]
        for line in stdout.splitlines()
        if line.strip().startswith("- ") and "access" in line.lower()
    ]
    if access_lines:
        summary["access_issues"] = access_lines[:5]
    if stderr.strip():
        summary["stderr"] = stderr.strip()
    return summary


def build_final_response(client: GeminiClient, user_request: str, tool_output: dict[str, Any]) -> str:
    prompt = f"""{SYSTEM_INSTRUCTION}

Write a concise coaching answer in the voice of a Magic coach, not a generic
formatter. Keep it short enough for a live demo.

Style requirements:
- Lead with the recommendation and confidence exactly in this shape:
  "KEEP — high confidence." or "MULLIGAN — high confidence."
- Use the recommendation and confidence labels from deterministic tool output.
- Avoid saying "premium opener" unless the tool output makes that phrase directly necessary.
- Do not emphasize "100.0% deck-relative percentile" in the main answer. You may omit it or mention it only as a secondary engine score.
- Explain the strategic reason in plain Magic language.
- Include at most 1-2 key numbers from the evaluator output.
- Every number must come from deterministic tool output. Do not add any new numbers.
- If an expensive top-end card matters, phrase it like this:
  "This is not part of the opening plan; treat it as late-game upside."

User request:
{user_request}

Deterministic tool output:
{tool_output["stdout"]}

Tool stderr:
{tool_output["stderr"]}
"""
    return client.generate_text(prompt).strip()


def fallback_response(tool_output: dict[str, Any]) -> str:
    summary = tool_output["summary"]
    if tool_output["returncode"] != 0:
        return "The deterministic evaluator failed:\n" + (tool_output["stderr"] or tool_output["stdout"])

    lines = []
    if summary.get("recommendation"):
        lines.append(f"{summary['recommendation']}.")
    if summary.get("confidence"):
        lines.append(f"Confidence: {summary['confidence']}.")
    if summary.get("percentile"):
        lines.append(f"Deck-relative percentile: {summary['percentile']}.")
    for issue in summary.get("access_issues", []):
        lines.append(issue)
    return "\n".join(lines) if lines else tool_output["stdout"]


def append_trajectory(log_path: Path, entry: dict[str, Any]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(entry, sort_keys=True) + "\n")


def run_agent(user_request: str, model: str, log_path: Path, deck_file: str | None = None) -> int:
    local_parse = parse_request_locally(user_request, deck_file)
    trajectory: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_request": user_request,
        "parsed_deck_file": local_parse.deck_file,
        "parsed_hand": local_parse.hand,
        "tool_called": None,
        "tool_input": None,
        "tool_output_summary": None,
        "final_response": None,
    }

    api_key = get_api_key()
    if not api_key:
        missing_key_note = (
            "Gemini API key is not configured, so the LLM planning/explanation step was skipped. "
            "Set GOOGLE_API_KEY or GEMINI_API_KEY to enable the Gemini-backed agent."
        )
        if local_parse.deck_file and local_parse.hand:
            trajectory["tool_called"] = "mulligan_evaluation"
            trajectory["tool_input"] = {"deck_file": local_parse.deck_file, "hand": local_parse.hand}
            tool_output = run_evaluator_tool(local_parse.deck_file, local_parse.hand)
            trajectory["tool_output_summary"] = tool_output["summary"]
            final_response = f"{missing_key_note}\n\nDeterministic evaluator result:\n{fallback_response(tool_output)}"
            trajectory["final_response"] = final_response
            append_trajectory(log_path, trajectory)
            print(final_response)
            return 2

        message = f"{missing_key_note} Please provide both a deck file and a seven-card hand."
        trajectory["tool_called"] = False
        trajectory["final_response"] = message
        append_trajectory(log_path, trajectory)
        print(message)
        return 2

    client = GeminiClient(api_key=api_key, model=model)
    plan = build_tool_plan(client, user_request, local_parse)
    deck_file = plan.get("deck_file")
    hand = plan.get("hand")

    if plan.get("clarification") or not deck_file or not hand:
        message = plan.get("clarification") or "Please provide both a deck file and a seven-card hand."
        trajectory["tool_called"] = False
        trajectory["final_response"] = message
        append_trajectory(log_path, trajectory)
        print(message)
        return 1

    trajectory["parsed_deck_file"] = deck_file
    trajectory["parsed_hand"] = hand
    trajectory["tool_called"] = "mulligan_evaluation"
    trajectory["tool_input"] = {"deck_file": deck_file, "hand": hand}

    tool_output = run_evaluator_tool(deck_file, hand)
    trajectory["tool_output_summary"] = tool_output["summary"]

    if tool_output["returncode"] != 0:
        final_response = fallback_response(tool_output)
        trajectory["final_response"] = final_response
        append_trajectory(log_path, trajectory)
        print(final_response)
        return tool_output["returncode"]

    try:
        final_response = build_final_response(client, user_request, tool_output)
    except Exception:
        final_response = fallback_response(tool_output)

    trajectory["final_response"] = final_response
    append_trajectory(log_path, trajectory)
    print(final_response)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    return run_agent(args.ask, args.model, Path(args.log_path), args.deck_file)


if __name__ == "__main__":
    raise SystemExit(main())

