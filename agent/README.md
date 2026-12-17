# StallSentinel agent (Fetch.ai)

`agent.py` — Agentverse hosted agent implementing the Agent Chat Protocol
with a deterministic, explainable stall-risk engine. Ask it "what is most
at risk?", "what is blocked?", or "draft a nudge", or paste your own board
(one task per line: `KAN-9 Ship login fix | owner: Maya | due: -3d |
updated: -9d | priority: high`).

## Agentverse / ASI:One

- Agent name: `StallSentinel`
- Agent handle: `@stallsentinel`
- Agent address: `agent1qftxqwugg7h45e3npy0t25e55sl4lsxdjr22glhc7ytxgvtplj43wzgcyu9`
- ASI:One: https://asi1.ai/ai/agent1qftxqwugg7h45e3npy0t25e55sl4lsxdjr22glhc7ytxgvtplj43wzgcyu9
- Chat: search StallSentinel in ASI:One (asi1.ai, Agents toggle ON) or use
  "Chat with Agent" on the Agentverse dashboard.

Status: logic + chat-protocol shapes smoke-tested locally against
uagents 0.26.1 / uagents-core 0.4.12 (`test_agent.py` PASS, 2026-12-13);
Agentverse hosted agent deployed 2026-12-14 (Generate Agent from the
functional description, not a verbatim paste of agent.py; ASI:One page
live and re-checked 2026-12-17).

## Run / test locally

```bash
pip install uagents
python test_agent.py   # logic + protocol smoke tests, no network agent
python agent.py        # run as a local uAgent (same file as hosted paste)
```

Hosted deploy: Agentverse → Launch an Agent → Build tab → paste
`agent.py` whole → Run. Profile/README/keywords paste pack:
`AGENTVERSE_PROFILE.md`. Note: on hosted Agentverse the `Agent(...)`
config is ignored (name/seed/address are platform-set) and globals reset
per invocation, so the agent is stateless by design.
