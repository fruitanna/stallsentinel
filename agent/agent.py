"""StallSentinel — Fetch.ai Agentverse hosted agent (Agent Chat Protocol).

Paste-ready for Agentverse Hosted Code Editor (Build tab, agent.py), and
runnable locally:  pip install uagents && python agent.py
Deterministic engine: no LLM, every risk point is explained.
Hosted notes (docs.agentverse.ai, checked 2026-12-13): Agent() config is
ignored on hosted (name/seed/address are set by Agentverse), agent.run()
is optional there but kept so the same file runs locally; hosted agents
reset globals per invocation, so this agent is stateless by design —
a user-supplied board must arrive inside a single message (see parse_board).
"""
import re
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

# Hosted: name/mailbox config would be ignored; mailbox=True is a local-only
# registration flow, so it is deliberately omitted for paste-compatibility.
agent = Agent(name="StallSentinel")
chat = Protocol(spec=chat_protocol_spec)

GREETING = (
    "Hi, I'm StallSentinel — I rank stalled project tasks by explainable "
    "risk (0-100, every point listed) and draft the chase-up message.\n\n"
    "Try:\n"
    "- \"what is most at risk?\" — ranked scan of the demo board\n"
    "- \"what is blocked?\" — blockers first\n"
    "- \"draft a nudge\" — chase-up message for the top risk\n"
    "- Or paste your own board, one task per line:\n"
    "  `KAN-9 Ship login fix | owner: Maya | due: -3d | updated: -9d | priority: high`\n"
    "  (due/updated are day offsets from today; owner may be empty; "
    "add `blocked-by: KAN-5` if blocked)"
)


def seed_board():
    t = datetime.now(timezone.utc)
    d = lambda n: t + timedelta(days=n)  # noqa: E731
    return [
        dict(key="KAN-1", summary="Migrate billing DB to new cluster", status="In Progress",
             priority="Highest", assignee="", due=d(-5), updated=d(-9), blocked_by=[]),
        dict(key="KAN-2", summary="Fix checkout timeout on mobile", status="In Progress",
             priority="High", assignee="Maya", due=d(-2), updated=d(-1), blocked_by=[]),
        dict(key="KAN-3", summary="Vendor API keys rotation", status="To Do",
             priority="High", assignee="", due=d(1), updated=d(-3), blocked_by=[]),
        dict(key="KAN-4", summary="Payment gateway upgrade", status="In Progress",
             priority="Medium", assignee="Maya", due=d(10), updated=d(-8), blocked_by=["KAN-5"]),
        dict(key="KAN-5", summary="Legal review of gateway contract", status="To Do",
             priority="Medium", assignee="Tom", due=d(14), updated=d(-16), blocked_by=[]),
        dict(key="KAN-10", summary="Audit S3 bucket policies", status="To Do",
             priority="Highest", assignee="", due=d(1), updated=d(-2), blocked_by=[]),
    ]


def parse_board(text):
    """Parse a user-pasted board from one message. Returns list or None.

    Line format: KEY summary | owner: Name | due: -3d | updated: -9d |
    priority: high | blocked-by: KAN-5   (all |-fields optional)
    """
    now = datetime.now(timezone.utc)
    items = []
    for line in text.splitlines():
        m = re.match(r"\s*([A-Za-z][\w]*-\d+)\s+(.+)", line)
        if not m:
            continue
        key, rest = m.group(1).upper(), m.group(2)
        parts = [p.strip() for p in rest.split("|")]
        it = dict(key=key, summary=parts[0], status="In Progress",
                  priority="Medium", assignee="", due=None,
                  updated=now, blocked_by=[])
        for p in parts[1:]:
            k, _, v = p.partition(":")
            k, v = k.strip().lower(), v.strip()
            if k in ("owner", "assignee"):
                it["assignee"] = v
            elif k in ("due", "updated"):
                dm = re.search(r"([+-]?\d+)\s*d", v)
                if dm:
                    it[k] = now + timedelta(days=int(dm.group(1)))
            elif k == "priority":
                it["priority"] = v.title() or "Medium"
            elif k in ("blocked-by", "blocked_by", "blocked"):
                it["blocked_by"] = [x.strip().upper() for x in v.split(",") if x.strip()]
            elif k == "status":
                it["status"] = v
        items.append(it)
    return items or None


def _days(delta):
    # round, don't floor: timedelta.days truncates, so a task due exactly
    # 5 days ago scores as 4 the instant any time elapses after seeding
    return round(delta.total_seconds() / 86400)


def score(it, now):
    factors = []
    if it["due"]:
        od = _days(now - it["due"])
        if od > 0:
            factors.append((35 + min(15, od), f"overdue by {od} day(s)"))
        elif od >= -2:
            factors.append((15, f"due within {abs(od)} day(s)"))
    elif it["status"] == "In Progress":
        factors.append((5, "in progress with no due date"))
    idle = _days(now - it["updated"])
    if idle >= 7:
        factors.append((30 if idle >= 14 else 20, f"no update for {idle} day(s)"))
    pr = it["priority"].lower()
    if not it["assignee"]:
        factors.append((15, "unassigned"))
        if pr in ("highest", "high"):
            factors.append((10, "unassigned despite high priority"))
    if pr == "highest":
        factors.append((15, "highest priority"))
    elif pr == "high":
        factors.append((10, "high priority"))
    if it["blocked_by"]:
        factors.append((20, f"blocked by {', '.join(it['blocked_by'])}"))
    s = min(100, sum(p for p, _ in factors))
    band = "critical" if s >= 60 else "at-risk" if s >= 35 else "watch" if s >= 15 else "healthy"
    return s, band, factors


def scan_text(board=None):
    now = datetime.now(timezone.utc)
    rows = sorted(((score(it, now), it) for it in (board or seed_board())),
                  key=lambda x: -x[0][0])
    lines = ["**StallSentinel scan (ranked by risk):**"]
    for (s, band, factors), it in rows:
        why = "; ".join(f"+{p} {r}" for p, r in factors) or "no risk factors"
        lines.append(f"- **{it['key']}** {it['summary']} — **{s}/100 ({band})**, "
                     f"owner {it['assignee'] or 'UNASSIGNED'}: {why}")
    top = rows[0]
    lines.append(f"\nChase first: **{top[1]['key']}** ({top[0][0]}/100). "
                 "Ask me to 'draft a nudge' and I will write the chase-up message.")
    return "\n".join(lines)


def nudge_text(board=None):
    now = datetime.now(timezone.utc)
    (s, band, factors), it = max(
        ((score(i, now), i) for i in (board or seed_board())),
        key=lambda x: x[0][0])
    why = "; ".join(r for _, r in factors) or "no risk factors"
    who = it["assignee"] or "team"
    return (f"**Draft nudge for {it['key']} ({s}/100, {band}):**\n\n"
            f"Hi {who}, quick check-in on {it['key']} (\"{it['summary']}\"). "
            f"StallSentinel flagged it {s}/100 — {why}. Could you post a short "
            "update on status, blockers, and whether the due date still holds? "
            "Happy to help unblock. Thanks!")


def answer(text: str) -> str:
    q = (text or "").strip().lower()
    if not q or q in ("hi", "hello", "hey", "help", "start", "menu", "?"):
        return GREETING
    board = parse_board(text)
    if any(w in q for w in ("nudge", "draft", "chase")):
        return nudge_text(board)
    if "block" in q and not board:
        return ("**KAN-4** Payment gateway upgrade is blocked by **KAN-5** "
                "(Legal review of gateway contract, no update for 16 days). "
                "Chase the blocker, not the blocked.\n\n" + scan_text())
    return scan_text(board)


@chat.on_message(ChatMessage)
async def handle(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(
        timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    try:
        # msg.text() extracts TextContent and ignores start/end-session
        # markers; fall back to manual extraction on older uagents-core.
        text = msg.text() if hasattr(msg, "text") else "".join(
            c.text for c in msg.content if isinstance(c, TextContent))
        reply = answer(text)
    except Exception:
        ctx.logger.exception("StallSentinel handler failed")
        reply = ("Sorry, that request hit an error. Try \"what is most at "
                 "risk?\" or \"draft a nudge\".")
    await ctx.send(sender, ChatMessage(
        timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
        content=[TextContent(type="text", text=reply)]))


@chat.on_message(ChatAcknowledgement)
async def ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"ack from {sender}")


agent.include(chat, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
