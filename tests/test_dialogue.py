"""Exercise the real graph with a deterministic model double."""
import asyncio
import json
import unittest

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from agent import build_agent
from cli import turn
from tools import LIMIT


class ScriptedModel(BaseChatModel):
    @property
    def _llm_type(self):
        return "scripted-test"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        last = messages[-1]
        if isinstance(last, ToolMessage):
            message = AIMessage(content=last.content)
        else:
            tool_name, arguments = json.loads(last.content)
            message = AIMessage(content="", tool_calls=[{
                "name": tool_name, "args": arguments, "id": f"call-{len(messages)}"
            }])
        return ChatResult(generations=[ChatGeneration(message=message)])


class DialogueTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.agent = build_agent(ScriptedModel())
        self.config = {"configurable": {"thread_id": "test"}}

    async def invoke(self, name, **kwargs):
        request = json.dumps([name, kwargs])
        reply = await turn(self.agent, self.config, request)
        snapshot = await self.agent.aget_state(self.config)
        tool_message = next(m for m in reversed(snapshot.values["messages"]) if isinstance(m, ToolMessage))
        self.assertLessEqual(len(tool_message.content), LIMIT)
        return reply, json.loads(tool_message.content)

    async def test_clarify_merge_and_recover(self):
        reply, result = await self.invoke("search_products", query="Cable Gland PG16")
        self.assertEqual(result["status"], "needs_clarification")
        self.assertIn("Nylon", reply)
        self.assertIn("Brass", reply)
        await self.invoke("get_product_details", product_id="P-0018")
        await self.invoke("add_to_shortlist", quantity=3)
        await self.invoke("add_to_shortlist", quantity=2)
        for name, args in [
            ("add_to_shortlist", {"quantity": -2}),
            ("add_to_shortlist", {"quantity": 1, "product_id": "P-0017"}),
            ("get_product_details", {"product_id": "missing"}),
            ("get_product_details", {"product_id": "P-0001"}),
        ]:
            _, error = await self.invoke(name, **args)
            self.assertEqual(error["status"], "error")
        _, result = await self.invoke("get_shortlist")
        self.assertEqual(result["items"][0]["quantity"], 5)
        self.assertEqual(result["known_totals"], {"MYR": "7.75"})
        self.config = {"configurable": {"thread_id": "other"}}
        _, result = await self.invoke("get_shortlist")
        self.assertEqual(result["items"], [])

    async def test_long_details_and_unknown_price(self):
        await self.invoke("search_products", query="PLB-VLV-GAT-50")
        _, details = await self.invoke("get_product_details", product_id="P-0061")
        self.assertEqual(details["product"]["id"], "P-0061")
        await self.invoke("search_products", query="SFT-BOT-S7")
        await self.invoke("add_to_shortlist", quantity=1)
        _, result = await self.invoke("get_shortlist")
        self.assertEqual(result["unpriced_items"], 1)
        self.assertEqual(result["known_totals"], {})

    async def test_no_hit_clears_selection(self):
        await self.invoke("search_products", query="SFT-BOT-S7")
        _, result = await self.invoke("search_products", query="xyzzyzz")
        self.assertEqual(result["status"], "no_results")
        _, error = await self.invoke("add_to_shortlist", quantity=1)
        self.assertEqual(error["status"], "error")

    async def test_async_search_waits_without_blocking_event_loop(self):
        import threading
        from unittest.mock import patch
        from services.search import HybridSearch

        entered = threading.Event()
        release = threading.Event()
        original = HybridSearch.find

        def slow_search(search, *args):
            entered.set()
            if not release.wait(2):
                raise TimeoutError("event loop did not release search")
            return original(search, *args)

        with patch.object(HybridSearch, "find", slow_search):
            pending = asyncio.create_task(self.invoke("search_products", query="CBL-PVC-25"))
            try:
                self.assertTrue(await asyncio.to_thread(entered.wait, 2))
                self.assertFalse(pending.done())
            finally:
                release.set()
            _, result = await pending
        self.assertEqual(result["status"], "selected")

    async def test_paginated_shortlist_keeps_grand_total(self):
        items = [dict(id=str(i), name="A catalog item " * 10, quantity=2,
                      price=1.25, uom="PCS", currency="MYR") for i in range(30)]
        await self.invoke("get_shortlist")
        await self.agent.aupdate_state(self.config, {"shortlist": {"items": items}}, as_node="model")
        _, first = await self.invoke("get_shortlist")
        self.assertIsNotNone(first["next_offset"])
        _, second = await self.invoke("get_shortlist", offset=first["next_offset"])
        self.assertEqual(second["items"][0]["id"], str(len(first["items"])))
        self.assertEqual(first["known_totals"], {"MYR": "75.00"})
        self.assertEqual(second["known_totals"], first["known_totals"])
