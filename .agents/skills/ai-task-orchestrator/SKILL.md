---
name: ai-task-orchestrator
description: Analyse each new request and recommend a compatible model and reasoning effort when asked for task or session routing.
---

Read [the owner's complete protocol](references/master-skill.md) before first use. Apply it for the requested duration in the current chat. Use the following portability rules.

For `router on`, enable the protocol in this chat until `router off`. A one-task request expires at completion. Preserve the project’s `setup` and any `resume` walkthrough. Do not start work just because routing was enabled.

Check available pairs with the host’s model inventory. With a local Codex CLI, `python3 tools/route.py --list` from the project root shows the intersection. Use any authorized native control for the requested scope and check the effective result. Report recommendations separately when the client cannot apply a change. Never write account settings or silently launch another session. The optional [CLI launcher](../../../tools/route.py) sets both options for a separate run when the user explicitly requests it. Do not execute the same request twice.

- Present the section 9 configuration before each distinct task. Keep minor follow-ups together. Only the lead presents the configuration. Continue immediately.
- Compare section 2 with the recipient's available models and effort levels. Recommend only a supported pair in the intersection. If the inventory is unavailable, label the recommendation provisional. If there is no match, report that and use the current session if suitable. Ask for an updated catalogue before recommending other models.
- Treat the performance table as unpopulated until evidence exists. Keep calibration in the session unless explicitly asked to save it. Distinguish a recommendation from a confirmed setting.
- Use the project roles in `.codex/agents/` only where delegation helps and is permitted. Give each a bounded question or owned files, relevant inputs, and a verification target. If delegation is unavailable, carry out those checks directly. Integrate the findings and verify the result before delivery.
- Preserve session scope. Do not copy private recordings, credentials or chat history to another service as an implicit part of handoff.
