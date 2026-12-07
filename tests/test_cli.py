import io
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import AsyncMock, patch

from agent import build_agent
from cli import main, run
from tests.test_dialogue import ScriptedModel


class CliTests(unittest.IsolatedAsyncioTestCase):
    async def test_batch_and_interactive_entry(self):
        with patch("cli.build_agent", return_value=object()), patch(
            "cli.turn", new_callable=AsyncMock, return_value="a catalog reply"
        ) as handle, redirect_stdout(io.StringIO()) as output:
            await run(["first", "second"], False)
            self.assertEqual(handle.await_args_list[0].args[1], handle.await_args_list[1].args[1])
            with patch("builtins.input", side_effect=["", "third", "/exit"]):
                await run([], False)
        self.assertIn("User: second", output.getvalue())
        self.assertEqual(handle.await_count, 3)

    async def test_model_failure_is_reported(self):
        agent = build_agent(ScriptedModel())
        with patch.object(ScriptedModel, "_generate", side_effect=RuntimeError("model failed")):
            with self.assertLogs("agent", level="INFO") as logs:
                with self.assertRaisesRegex(RuntimeError, "model failed"):
                    await agent.ainvoke({"messages": [("user", "find a bolt")]},
                                        {"configurable": {"thread_id": "failure"}})
        self.assertIn("Model call failed", " ".join(logs.output))


class ConfigTests(unittest.TestCase):
    def test_cli_reports_missing_key(self):
        with patch.dict(os.environ, {}, clear=True), patch("agent.load_local_env"), patch(
            "sys.argv", ["cli"]
        ), patch("sys.stderr", new_callable=io.StringIO) as stderr:
            with self.assertRaises(SystemExit) as error:
                main()
            self.assertEqual(error.exception.code, 2)
            self.assertIn("OPENAI_API_KEY", stderr.getvalue())

    def test_default_openai_config(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-placeholder"}, clear=True), patch(
            "agent.load_local_env"
        ), patch("agent.ChatOpenAI", return_value=ScriptedModel()) as constructor:
            build_agent()
        self.assertEqual(constructor.call_args.kwargs["model"], "gpt-6-luna")
        self.assertEqual(constructor.call_args.kwargs["reasoning_effort"], "none")
