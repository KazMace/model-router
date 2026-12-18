---
name: "model-router"
description: "Splits a task into parts and hands the big separate parts to lean helper agents on the cheapest model that can do each one well (Fable for the hardest thinking, then Opus, Sonnet, and Haiku for the simplest), so the whole task uses fewer tokens: main chat, hand-overs and agents counted together. Use whenever the user says \"model router\", \"route this\", \"use the right model\", \"use cheaper models\", \"save tokens\" or \"which model for this\", and for any larger Claude Code task that mixes hard parts (design, tricky bugs) with routine parts (searching, renaming, running tests), even if the user does not name the skill."
---

# Model router

The main chat keeps its own model. This skill splits the work into pieces and hands the big separate pieces to helper agents with the `model` set to the right tier.

The aim is fewer tokens for the whole task, counting the main chat, the briefs and replies, and every agent. Every request re-sends its whole context, so tokens are roughly the number of requests times the size of the context. Two things follow: an agent pays off only when it keeps a lot of reading out of the main chat, and both the main chat and the agents should use as few requests as they can.

## The ladder (top is smartest and dearest, bottom is fastest and cheapest)

1. **fable**: the hardest thinking only.
   - System design and architecture choices
   - Bugs that have already beaten a lower model once
   - Big decisions where a wrong answer costs hours
   - NOT for security testing, prompt injection or exploit work: Fable has extra safety limits on cyber topics and may refuse. Send those to opus.
2. **opus**: large or careful work.
   - Building a feature across many files
   - Refactors, code review, writing the plan
   - AI agent security and prompt injection testing
3. **sonnet**: normal everyday coding.
   - A feature or fix in one or two files
   - Writing tests, small HTML pages, docs
4. **haiku**: quick simple jobs.
   - Finding files or text across the project
   - Renaming, formatting, tidying
   - Reading logs and summarising them
   - Simple lookups and checks

## How to run it

1. Break the task into small steps.
2. Decide which steps go to an agent. Give an agent a part that is big and can really be done separately: many files to read or write, or many steps. A small step (one search, one test run, a small edit) stays in the main chat, because an agent costs a set-up and its own requests. Put small routine parts together into one agent rather than one agent each. If nothing is big enough, use no agent: say so in one line and just do the task the normal way, without a plan or extra checking rounds, because the rest of this skill then has nothing to save.
3. For each agent, pick the lowest tier that can do the part well. Go one tier up only if the part is risky or hard.
4. Show the user a short plan (see the example below), then start the work in the same turn. Do not stop to ask for a go-ahead: the user has already given the task.
5. Start each agent with the Agent tool, `subagent_type: "router-worker"`, and `model` set to `fable`, `opus`, `sonnet` or `haiku`. The router-worker agent has only file and shell tools, so each of its requests carries about 4,000 tokens of set-up instead of about 25,000 for `general-purpose`, and it already knows to save turns and to reply in five lines. Use `general-purpose` only for a part that needs web search or other tools. If `router-worker` is not in the list of agent types, say so once and use `general-purpose`. Never use a fork for a routed part: a fork ignores `model`.
6. Start all the agents that do not need each other's results in one message, so they run side by side, as normal calls (not background). The main chat then waits without spending requests, and gets all the replies in one turn. Each background agent that finishes wakes the main chat for a request that re-sends its whole context, so use background only when the main chat has a long part of its own (many steps) to do meanwhile. Do the main chat's short parts (one or two commands) before starting the agents, or in the same message.
7. Keep each brief short: the goal, the files, the facts the agent cannot find quickly itself, and the quality bar with how to check it (for example "the tests must pass and must fail if you plant a typical fault in the module; try two such faults"). The agent then checks its own work on the cheap model, instead of the main chat doing it on the dear one. Not the conversation, not file contents the agent can read.
8. Check every agent's result with one command where you can (run the whole test suite once, one `git diff --stat` or one grep), rather than reading files again. Look closer only at what fails. Do not add rounds of checking that the task does not need, such as a second agent to re-verify work that already passed, or the main chat redoing an agent's checks.
9. If a step fails its check or the answer looks weak, rerun only that step and say so. If it ran below `high` effort, first try the same model at `high` (cheaper than a dearer model); if it already ran at `high`, or fails again, go one tier up at `high`.

### Example plan

```
Plan:
1. Find where the session token is read - main chat
2. Work out why login fails now and then, and fix it - agent, opus, high effort
3. Write tests for the three changed modules - agent, sonnet, medium effort
4. Run the tests, tidy formatting - main chat
```

## Saving requests in the main chat

- Put tool calls that do not depend on each other in the same message.
- Do bulk work with one script or command instead of file by file.
- Do not read files that an agent is handling; the agent's five-line reply is enough unless a check fails.
- Do not send a message only to say you are waiting.

## Rules

- Do not use fable for anything haiku or sonnet could do.
- If a job needs the same files read again and again, keep it in one agent or in the main chat instead of splitting it. Every new agent starts from zero and reads everything again.
- Steps that need each other's results run one after another. Steps that do not run at the same time.
- Effort: set each agent's `effort` to fit its part. `low` for routine parts (reading files, running tests, renaming, formatting, sorting or summarising). `medium` for normal coding (a feature, tests, a spec to implement). `high` for the hardest part: a bug whose cause is not obvious, a rule with edge cases that must be exactly right, a design choice. Effort is cheaper than a tier: a lower model at `high` often beats a dearer model at `medium`. Use `xhigh` or `max` only when the user asks for it.
- Nothing goes live and nothing is committed without the user's yes.

## Setup

The `router-worker` agent ships with this skill as `router-worker.md`. It must be copied to `~/.claude/agents/router-worker.md` (or a project's `.claude/agents/`) once; Claude Code does not load agents from a skill folder.
