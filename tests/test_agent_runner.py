import io
import json
import os
import shutil
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import agent_runner


class TestAgentRunner(unittest.TestCase):
    def test_parse_request_locally_extracts_deck_hand_and_play_draw(self):
        parsed = agent_runner.parse_request_locally(
            "On the play with data/demo_msh_deck.txt, I have 1, 2, 3, 4, 5, 8, 12. Keep?"
        )

        self.assertEqual(parsed.deck_file, "data/demo_msh_deck.txt")
        self.assertEqual(parsed.hand, "p 1, 2, 3, 4, 5, 8, 12")

    def test_parse_args_accepts_deck_file_option(self):
        args = agent_runner.parse_args([
            "--deck-file",
            "data/demo_msh_deck.txt",
            "--ask",
            "Hi friend, my hand is Island, Plains, Avengers Tower, A.I.M. Scientists, Atlantis Attacks, Bold Biochemist, Brave Brawler.",
        ])

        self.assertEqual(args.deck_file, "data/demo_msh_deck.txt")
        self.assertEqual(
            args.ask,
            "Hi friend, my hand is Island, Plains, Avengers Tower, A.I.M. Scientists, Atlantis Attacks, Bold Biochemist, Brave Brawler.",
        )

    def test_parse_request_locally_uses_deck_file_option_and_conversational_hand(self):
        parsed = agent_runner.parse_request_locally(
            "Hi friend, I'm on the play and my hand is Island, Plains, Avengers Tower, A.I.M. Scientists, Atlantis Attacks, Bold Biochemist, Brave Brawler. What do you think?",
            "data/demo_msh_deck.txt",
        )

        self.assertEqual(parsed.deck_file, "data/demo_msh_deck.txt")
        self.assertEqual(
            parsed.hand,
            "p Island, Plains, Avengers Tower, A.I.M. Scientists, Atlantis Attacks, Bold Biochemist, Brave Brawler",
        )

    def test_tool_plan_prefers_local_deck_file(self):
        fake_client = Mock()
        fake_client.generate_text.return_value = json.dumps(
            {
                "tool": "mulligan_evaluation",
                "deck_file": "data/other_deck.txt",
                "hand": "p 1, 2, 3, 4, 5, 8, 12",
                "clarification": None,
            }
        )

        plan = agent_runner.build_tool_plan(
            fake_client,
            "On the play, I have 1, 2, 3, 4, 5, 8, 12.",
            agent_runner.ParsedRequest("data/demo_msh_deck.txt", "p 1, 2, 3, 4, 5, 8, 12"),
        )

        self.assertEqual(plan["deck_file"], "data/demo_msh_deck.txt")

    def test_summarize_tool_output_captures_source_of_truth_fields(self):
        stdout = """Recommendation: KEEP

Keep Confidence:
High

Deck-relative percentile: 100.0%
- Atlantis Attacks is expensive top-end; access by turn 7: 19.2% play
"""

        summary = agent_runner.summarize_tool_output(stdout, "", 0)

        self.assertEqual(summary["recommendation"], "KEEP")
        self.assertEqual(summary["confidence"], "High")
        self.assertEqual(summary["percentile"], "100.0%")
        self.assertIn("Atlantis Attacks is expensive top-end", summary["access_issues"][0])

    def test_no_api_key_fails_gracefully_and_logs_trajectory(self):
        tmpdir = Path(".test_agent_runner_tmp")
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmpdir, ignore_errors=True))

        log_path = tmpdir / "agent_trajectory.jsonl"
        output = io.StringIO()

        with patch.dict(os.environ, {"GOOGLE_API_KEY": "", "GEMINI_API_KEY": ""}, clear=False):
            with redirect_stdout(output):
                code = agent_runner.run_agent(
                    "On the play with data/demo_msh_deck.txt, I have 1, 2, 3, 4, 5, 8, 12. Keep?",
                    "test-model",
                    log_path,
                )

        self.assertEqual(code, 0)
        rendered = output.getvalue()
        self.assertIn("Set GOOGLE_API_KEY or GEMINI_API_KEY", rendered)
        self.assertIn("Recommendation: KEEP", rendered)
        self.assertIn("Next-hand comparison:", rendered)
        self.assertIn("HAND SUMMARY", rendered)
        self.assertIn("Baseline: 7 cards", rendered)
        self.assertIn("Live Draws:", rendered)
        self.assertIn("Functionality:", rendered)
        self.assertIn("Hit/miss case:", rendered)
        self.assertIn("The miss case is still playable", rendered)
        self.assertIn("Atlantis Attacks", rendered)

        entries = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["parsed_deck_file"], "data/demo_msh_deck.txt")
        self.assertEqual(entries[0]["parsed_hand"], "p 1, 2, 3, 4, 5, 8, 12")
        self.assertEqual(entries[0]["tool_called"], "mulligan_evaluation")
        self.assertEqual(entries[0]["tool_output_summary"]["recommendation"], "KEEP")

    def test_no_api_key_uses_deck_file_option_without_deck_in_ask(self):
        tmpdir = Path(".test_agent_runner_tmp")
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmpdir, ignore_errors=True))

        log_path = tmpdir / "agent_trajectory.jsonl"
        output = io.StringIO()

        with patch.dict(os.environ, {"GOOGLE_API_KEY": "", "GEMINI_API_KEY": ""}, clear=False):
            with redirect_stdout(output):
                code = agent_runner.run_agent(
                    "Hi friend, I'm on the play and my hand is Island, Plains, Avengers Tower, A.I.M. Scientists, Atlantis Attacks, Bold Biochemist, Brave Brawler. What do you think?",
                    "test-model",
                    log_path,
                    "data/demo_msh_deck.txt",
                )

        self.assertEqual(code, 0)
        rendered = output.getvalue()
        self.assertNotIn("Deterministic evaluator result:", rendered)
        self.assertIn("Recommendation: KEEP", rendered)
        self.assertIn("Next-hand comparison:", rendered)
        self.assertIn("HAND SUMMARY", rendered)
        self.assertIn("Baseline: 7 cards", rendered)
        self.assertIn("Live Draws:", rendered)
        self.assertIn("Functionality:", rendered)
        self.assertIn("Hit/miss case:", rendered)
        self.assertIn("The miss case is still playable", rendered)

        entries = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(entries[0]["parsed_deck_file"], "data/demo_msh_deck.txt")
        self.assertEqual(
            entries[0]["parsed_hand"],
            "p Island, Plains, Avengers Tower, A.I.M. Scientists, Atlantis Attacks, Bold Biochemist, Brave Brawler",
        )
        self.assertEqual(entries[0]["tool_input"]["deck_file"], "data/demo_msh_deck.txt")

    def test_api_key_invokes_gemini_and_uses_tool_output_for_stats(self):
        tmpdir = Path(".test_agent_runner_tmp")
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmpdir, ignore_errors=True))

        tool_stdout = """Recommendation: KEEP

Keep Confidence:
High

Deck-relative percentile: 100.0%
- Atlantis Attacks is expensive top-end; access by turn 7: 19.2% play
"""
        fake_tool_output = {
            "tool": "mulligan_evaluation",
            "command": ["mocked"],
            "returncode": 0,
            "stdout": tool_stdout,
            "stderr": "",
            "summary": agent_runner.summarize_tool_output(tool_stdout, "", 0),
        }
        fake_client = Mock()
        fake_client.generate_text.side_effect = [
            json.dumps(
                {
                    "tool": "mulligan_evaluation",
                    "deck_file": "data/demo_msh_deck.txt",
                    "hand": "p 1, 2, 3, 4, 5, 8, 12",
                    "clarification": None,
                }
            ),
            "KEEP. Atlantis Attacks access by turn 7 is 19.2% on the play.",
        ]

        with patch.dict(os.environ, {"GOOGLE_API_KEY": "test-key", "GEMINI_API_KEY": ""}, clear=False):
            with patch.object(agent_runner, "GeminiClient", return_value=fake_client) as gemini_cls:
                with patch.object(agent_runner, "run_evaluator_tool", return_value=fake_tool_output) as tool:
                    with redirect_stdout(io.StringIO()):
                        code = agent_runner.run_agent(
                            "On the play with data/demo_msh_deck.txt, I have 1, 2, 3, 4, 5, 8, 12. Keep?",
                            "test-model",
                            tmpdir / "agent_trajectory.jsonl",
                        )

        self.assertEqual(code, 0)
        gemini_cls.assert_called_once_with(api_key="test-key", model="test-model")
        self.assertEqual(fake_client.generate_text.call_count, 2)
        tool.assert_called_once_with("data/demo_msh_deck.txt", "p 1, 2, 3, 4, 5, 8, 12")

        final_prompt = fake_client.generate_text.call_args_list[1].args[0]
        self.assertIn("Deterministic tool output:", final_prompt)
        self.assertIn("Recommendation: KEEP", final_prompt)
        self.assertIn("Atlantis Attacks is expensive top-end; access by turn 7: 19.2% play", final_prompt)
        self.assertIn("KEEP — high confidence.", final_prompt)
        self.assertIn("not a generic\nformatter", final_prompt)
        self.assertIn("Include at most 1-2 key numbers", final_prompt)
        self.assertIn("Do not emphasize \"100.0% deck-relative percentile\"", final_prompt)
        self.assertIn("This is not part of the opening plan; treat it as late-game upside.", final_prompt)

        entries = [
            json.loads(line)
            for line in (tmpdir / "agent_trajectory.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(entries[0]["tool_output_summary"]["recommendation"], "KEEP")
        self.assertEqual(entries[0]["tool_output_summary"]["percentile"], "100.0%")
        self.assertIn("19.2% play", entries[0]["tool_output_summary"]["access_issues"][0])


if __name__ == "__main__":
    unittest.main()

