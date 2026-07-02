"""Tests for the MCP server wrapper.

The `mcp` package is an optional dependency, so the whole module is skipped
when it is not installed. The tests only exercise the thin wrapper contract:
tool registration and verbatim relay of deterministic engine output.
"""

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    import mcp  # noqa: F401
    HAS_MCP = True
except ImportError:
    HAS_MCP = False


@unittest.skipUnless(HAS_MCP, "optional 'mcp' package is not installed")
class TestMcpServer(unittest.TestCase):
    def test_registers_evaluate_opening_hand_tool(self):
        import asyncio

        import mcp_server

        tools = asyncio.run(mcp_server.mcp.list_tools())
        self.assertEqual([tool.name for tool in tools], ["evaluate_opening_hand"])
        self.assertEqual(
            sorted(tools[0].inputSchema["required"]), ["deck_file", "hand"]
        )

    def test_tool_relays_deterministic_engine_output(self):
        import mcp_server

        result = mcp_server.evaluate_opening_hand(
            "data/sample_deck.txt",
            "p Forest, Mountain, Llanowar Elves, Goblin Piker, Giant Growth, "
            "Centaur Courser, Colossal Dreadmaw",
        )
        self.assertIn("Recommendation:", result)

    def test_tool_reports_evaluator_failure(self):
        import mcp_server

        result = mcp_server.evaluate_opening_hand("data/no_such_deck.txt", "p 1,2,3,4,5,6,7")
        self.assertIn("The deterministic evaluator failed", result)


if __name__ == "__main__":
    unittest.main()
