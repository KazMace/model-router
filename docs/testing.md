# How it was tested

Everything here was run by Claude Code on my own server, on my Claude subscription, between 10 and 18 December 2026. I set the goals and approved each round. Claude wrote the test jobs, the checkers and the run scripts.

## The idea

Give the same job to Claude many times. Some runs use the skill, some do not. A separate checker scores the finished work. Then compare score, cost, tokens and time.

## The main job (kit A)

It is in [test-kit/](../test-kit/). A small Python project called `stockroom`, with nine parts to do:

- A: find and fix a bug behind one failing test.
- B: rename a function everywhere.
- C: count errors in a 30,000-line log.
- D and E: write tests for six modules.
- F: write four modules from their specs.
- G: fix three more bugs.
- H: read 60 incident notes and sort each into a category.
- I: write a one-line API list for every public function.

The full wording is in [test-kit/fixture/TASK.md](../test-kit/fixture/TASK.md).

The job was made to mix hard parts with routine parts, because that is what the skill is for. That also means it was built to suit the skill. A different mix may give different results.

## The checker

It is in [test-kit/checker/](../test-kit/checker/). The run never sees it. It gives 18 points. It runs hidden tests, compares the log report and the incident list with known answers, and plants faults in the code to see whether the tests the run wrote can catch them.

The checker can tell done from not done. I ran the published copy again on 18 December 2026 before writing this:

- the untouched job scores 0 out of 18,
- the solved copy in [test-kit/solved/](../test-kit/solved/) scores 18 out of 18.

For the bug-fix parts it also checks that the test files have not been changed, so a run cannot score by editing the tests. It needs Linux, because it works in `/dev/shm`.

## One run

Each run is one headless Claude Code session:

- a fresh copy of the job in a memory folder,
- one prompt: "Do all nine parts described in TASK.md in this folder...",
- for a skill run the skill is put in the copy under a test name (for example `router-swap`) and the prompt starts with that name, so my installed skill cannot be used by mistake. For a no-skill run my installed skill is blocked.
- tools allowed: Bash, Read, Edit, Write, Glob, Grep, Agent, Skill, SendMessage,
- in the last round, a spending cap of $20 and a time limit of 50 minutes.

When the session ends, the script notes the wall time and runs the checker.

Runs in a batch were started side by side. That is how real work would go on my server, but it means runs compete for the machine and for my plan's rate limits, so time figures move about.

## What is counted

- **Score**: from the checker.
- **Cost**: the `total_cost_usd` in Claude Code's final record for the run. This is API pricing. I am on a subscription, so it is a measure and not a bill.
- **Tokens**: input, output, cache read and cache write, added over the main chat and every helper. Most of it is cache read, which is cheap in dollars but still counts against a plan's limits.
- **Time**: wall seconds from start to finish of the session.

A run only counts as a result if the session finished normally and the checker ran. Runs that hit a usage limit are listed in [all-runs.md](all-runs.md) and left out of every average.

## The versions tested (the "arm" column)

| Arm | Round | What it is | Text |
| --- | --- | --- | --- |
| `with` / `old` | 1, 2, 4 | My original skill. Helpers are the standard general-purpose agent. | [old-original.md](../tested-versions/old-original.md) |
| `without` / `none` | all | No skill. | |
| `new` | 2 (run 1) | First cheaper draft. | not kept |
| `new` | 2 (runs 2 to 4), 3 | Second draft: Haiku as the default helper. | not kept |
| `fast` | 3 | Speed draft: one Haiku helper per file. | not kept |
| `haikusolo`, `sonnetsolo` | 2 | No skill, with the main chat itself on Haiku or Sonnet. | |
| `new` | 6, kit A runs 1 to 3 | Token draft v1: lean helper plus rules to save requests. | [round6-new-v1.md](../tested-versions/round6-new-v1.md) |
| `new` | 6, kit A runs 4 to 6 | Token draft v2. | [round6-new-v2.md](../tested-versions/round6-new-v2.md) |
| `noagent` | 6 | Token draft v2 without the lean helper file, so it falls back to the standard agent. | same as v2 |
| `new` | 6, kits H and T, kit C runs 1 and 2 | Token draft v3: v2 plus an effort rule. | [round6-new-v3.md](../tested-versions/round6-new-v3.md) |
| `new` | 6, kit B, kit C runs 3 and 4 | Token draft v4: v3 plus one line. | [round6-new-v4.md](../tested-versions/round6-new-v4.md) |
| `swap` | 6 | **The published version**: the original with one line changed so helpers are the lean `router-worker`. | [skills/model-router/SKILL.md](../skills/model-router/SKILL.md) |

Three draft texts were not kept. I can describe them but you cannot read them. That is a gap.

## The small jobs

Four small jobs were used to see what the skill costs when there is nothing worth handing out:

- **Round 1 job**: 4 points. One hard bug, a rename in 12 files, a log count, some tests.
- **Kit C**: 1 point. Fix one bug behind failing tests.
- **Kit H**: 10 points. Fix invoice rules to match a spec.
- **Kit T**: 8 points. Write one function from a spec.
- **Kit B**: 20 points. A second large mixed job, in JavaScript.

Only kit A is in this repo. The others are described here and their results are reported, but you cannot rerun them from what is published.

## The trigger test

Twenty short prompts, ten that should start the skill and ten that should not. Each was sent once with only read tools, and I recorded whether Claude called the skill. The prompts are in [results/trigger-prompts.tsv](../results/trigger-prompts.tsv).

## Blind re-count

My log for round 4 says the first batch (four runs with the original skill, four without) was re-counted by a separate AI helper that was given the logs under random labels and did not know which runs used the skill. I have the log entry. I have not re-checked that step for this write-up.

## Run it yourself

You need Claude Code and Python 3.

1. Copy `test-kit/fixture` to an empty folder.
2. In that folder, start Claude Code and give it the prompt above, with or without `/model-router` in front.
3. When it finishes, run `python3 test-kit/checker/check_all.py <that folder>`. The last line is the score.

A run of the main job used between 1.1 and 7.7 million tokens in my tests. Do not start many at once. I did, and it ate a whole usage window in twelve minutes.
