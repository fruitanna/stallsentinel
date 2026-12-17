# 🛷 StallSentinel

**Some work doesn't fail loudly. It just goes quiet.**

StallSentinel is the agent you hire to notice. It scans a project board, ranks
what is stalling — with every point of the score explained — and drafts the
awkward chase-up message so you don't have to write it. It never sends
anything itself; you review, you send.

**▶ Try it live (no login, 30 seconds): https://fruitanna.github.io/stallsentinel/**

Built for Merry Shipmas 2026, Fetch.ai Main Challenge ("Get your agent hired").

## The problem

Every team has tasks that aren't blocked loudly — they just go quiet: overdue,
unassigned, untouched for two weeks while everyone assumes someone else is
chasing them. Dashboards show what happened. Nobody says what to chase today,
and writing the "hey, any update??" message is the part everyone avoids.

## How it works

1. **Scan** — open the live demo (seeded board), or paste your own tasks, one
   per line. Everything runs 100% in your browser; your tasks never leave
   the tab. No account, no upload.
2. **See why** — each task gets a deterministic 0–100 stall-risk score with
   every point listed: overdue +35…50 · no update ≥7d +20 / ≥14d +30 ·
   blocked +20 · unassigned +15 (+10 more if high priority) · Highest
   priority +15 / High +10 · due within 2 days +15. No black box — you can
   defend the ranking in standup.
3. **Copy the nudge** — gentle, firm, or escalation tone, ready to paste into
   Slack / email / the ticket. Plus a standup digest, a workload-balance
   view, shareable board links, and a downloadable Markdown report.

### 30-second try

1. Open https://fruitanna.github.io/stallsentinel/ — the Quiet List at the
   top is tonight's three quietest tasks on the demo board.
2. Tap one, flip the nudge tone (gentle → firm → escalation).
3. Scroll to "Try it on your own board": load a preset (🐙 GitHub issues /
   📓 Notion tasks / 📐 Linear tickets) or paste 3–5 of your real tasks —
   one per line, only the title is required:
   `Title | assignee | due in days (negative = overdue) | priority | status | idle days | blocked by`

Then tell us one honest thing: was the ranking believable?
[Discussions](https://github.com/fruitanna/stallsentinel/discussions) — or
screenshot your Stall Score card / Quiet List and show us.

## Agentverse / ASI:One

The same deterministic engine runs as a Fetch.ai agent (Agent Chat Protocol):
ask it "what is most at risk?", "what is blocked?", or "draft a nudge", or
paste your own board.

- Agent name: `StallSentinel`
- Agent handle: `@stallsentinel`
- Agent address: `agent1qftxqwugg7h45e3npy0t25e55sl4lsxdjr22glhc7ytxgvtplj43wzgcyu9`
- ASI:One: https://asi1.ai/ai/agent1qftxqwugg7h45e3npy0t25e55sl4lsxdjr22glhc7ytxgvtplj43wzgcyu9
- Agent code: [`agent/agent.py`](agent/agent.py) (single file, stdlib +
  `uagents` only, no API key — scoring is deterministic, no LLM)
- Run/test locally: `pip install uagents && python agent/test_agent.py`

## Real User Feedback

Honest ledger, updated daily. Peer builders testing each other at the event
do **not** count as outside users, and we won't pretend they do.

- **Outside users so far: 0** (as of 2026-12-17; live link public since 2026-12-13). First outside tester gets slot 1 below — with their permission,
  their words verbatim, no inflation.

| # | Date | Who (handle + channel) | What they ran | Verbatim feedback |
|---|------|------------------------|---------------|-------------------|
| 1 | — | awaiting first outside tester | — | "—" |

Tried it on your own tasks? Reply in
[Discussions](https://github.com/fruitanna/stallsentinel/discussions) with the
one thing that was most useful — or a screenshot of your result.

## Progress

See [CHANGELOG.md](CHANGELOG.md) — built in the open during Shipmas week,
including the parts that haven't happened yet.

## Honest limits

- Paste-only for now: no Jira/Asana/Linear sync yet.
- Scoring weights are priors, not learned from your board — tell us which
  weight you'd change first.
- It drafts nudges; it never sends them. A human always presses send.

## License

MIT
