---
name: "model-router"
description: "Splits a task into parts and hands the big separate parts to helper agents on the cheapest model that can do each one well (Fable for the hardest thinking, then Opus, Sonnet, and Haiku for the simplest), running separate parts side by side where the machine allows. Use whenever the user says \"model router\", \"route this\", \"use the right model\", \"use cheaper models\", \"save tokens\" or \"which model for this\", and for any larger Claude Code task that mixes hard parts (design, tricky bugs) with routine parts (searching, renaming, running tests), even if the user does not name the skill."
---

# Model router

The main chat keeps its own model. This skill splits the work into pieces and hands the big separate pieces to a helper agent (the Agent tool) with the `model` set to the right tier.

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
2. Decide which steps go to an agent. There is no fixed limit on the number of agents. Give an agent each part that is big enough and can really be done separately, and run parts that do not need each other's results side by side. The main chat does every other step itself. If no part is big enough to be worth an agent, use none: a tiny step (one search, one test run, a small edit) is cheaper in the main chat, because a new agent must load its setup and read the files from zero. The other way round, when the main chat is on fable or opus, bulk routine work (reading many files, wide searches, long logs) is worth a haiku agent: the main chat's rate is high, and whatever it reads stays in its context and is paid for again on every later turn.
3. For each agent, pick the lowest tier that can do the part well, because each step up the ladder costs much more. Go one tier up only if the part is risky or hard.
4. Show the user a short plan (see the example below), then start the work in the same turn. Do not stop to ask for a go-ahead: the user has already given the task.
5. Start each agent with the Agent tool, setting `subagent_type` to `router-worker` (a lean helper with only file and shell tools) and `model` to `fable`, `opus`, `sonnet` or `haiku`. The agent starts with no memory of this chat, so put the files and facts it needs in the prompt, and only those, not the whole conversation.
6. Tell each agent to reply with a short summary: what it found or changed, and the paths of the files it touched. No full file contents or full logs, because everything an agent sends back is paid for again in the main chat.
7. If a step fails or the answer looks weak, rerun that step one tier higher and say so.
8. Check every agent's result yourself before telling the user it is done. Check the cheap way: look at the changed lines or run the test, rather than reading whole files again.

### Example plan

```
Plan:
1. Find where the session token is read - main chat
2. Work out why login fails now and then, and fix it - agent, opus, high effort
3. Run the tests - main chat
4. Tidy formatting in the files touched - main chat
```

## Rules

- Do not use fable for anything haiku or sonnet could do. It costs much more.
- If a job needs the same files read again and again, keep it in one agent or in the main chat instead of splitting it. Every new agent starts from zero and reads everything again.
- Steps that need each other's results run one after another. Steps that do not can run at the same time.
- Effort: set each agent's `effort` to fit its part. `low` for routine parts (reading files, running tests, renaming, formatting). `medium` for normal coding (a feature or fix in one or two files). `high` only for the hardest part of the task. Use `xhigh` or `max` only when the user asks for it, because they cost much more.
- Nothing goes live and nothing is committed without the user's yes.
