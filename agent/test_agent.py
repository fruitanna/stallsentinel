"""Local smoke tests: pip install uagents && python test_agent.py
Tests logic + chat-protocol message shapes without starting the agent."""
import asyncio
from datetime import datetime, timezone
from uuid import uuid4

from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement, ChatMessage, StartSessionContent, TextContent,
)

import agent as A

# intent routing (incl. the old and/or precedence bug: bare "chase" = nudge)
assert A.answer("") == A.GREETING
assert A.answer("hi") == A.GREETING
assert "Draft nudge" in A.answer("chase this please")
assert "Draft nudge" in A.answer("draft a nudge")
assert "blocked by" in A.answer("what is blocked?")
scan = A.answer("what is most at risk?")
assert "KAN-1" in scan and "100/100 (critical)" in scan, scan

# user-pasted board in one message (hosted agents are stateless)
board = A.parse_board(
    "ABC-1 Ship login | owner: Maya | due: -3d | updated: -9d | priority: high\n"
    "ABC-2 Docs refresh | due: 5d | updated: 0d | priority: low")
assert board and len(board) == 2 and board[0]["assignee"] == "Maya"
out = A.answer("scan this:\nABC-1 Ship login | due: -3d | updated: -9d | priority: high")
assert "ABC-1" in out and "overdue by 3" in out, out
assert A.parse_board("no tasks here") is None

# chat protocol shapes: start-session + text, msg.text() extraction
msg = ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(), content=[
    StartSessionContent(type="start-session"),
    TextContent(type="text", text="what is blocked?")])
assert msg.text() == "what is blocked?"
ack = ChatAcknowledgement(timestamp=datetime.now(timezone.utc),
                          acknowledged_msg_id=msg.msg_id)
assert ack.acknowledged_msg_id == msg.msg_id

# handler end-to-end with a fake context (ack first, then reply)
sent = []
class FakeCtx:
    class logger:
        @staticmethod
        def info(*a): pass
        @staticmethod
        def exception(*a): raise AssertionError("handler raised")
    async def send(self, to, m): sent.append(m)
asyncio.run(A.handle(FakeCtx(), "agent1qtest", msg))
assert isinstance(sent[0], ChatAcknowledgement), sent
assert isinstance(sent[1], ChatMessage) and "KAN-4" in sent[1].text(), sent

print("ALL TESTS PASS")
print(scan)
