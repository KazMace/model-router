# model-router

A small skill for Claude Code. It splits a big job into parts and hands the routine parts to helper agents on cheaper models, while the main chat keeps the hard thinking.

**Status: a personal tool, tested on one machine, by me and the AI I was testing. Read the limits before you trust the numbers.**

I am Kaiser Mace. I designed and directed this and I decided what went in. The skill text, the test job, the checker and the test runs were written and run by Claude Code under my direction. These documents were drafted by Claude from the run logs and my notes, in my words where it could. No person or firm outside the project has reviewed any of it.

This is not a new idea. Claude Code already lets a helper agent run on a different model, and other people have written routers. I have not surveyed them. I am publishing mine because I measured it, and because the measuring taught me more than the skill did.

## What it does

When you type `/model-router` followed by a task, Claude:

1. Breaks the task into steps.
2. Keeps small steps in the main chat.
3. Gives each big, separate part to a helper agent on the lowest model that can do it well (Haiku, Sonnet, Opus or Fable).
4. Runs parts side by side when they do not need each other's results.
5. Checks every helper's work before telling you it is done.

The helper is a lean agent called `router-worker`. It has six tools instead of the full set, so each request it makes is much smaller.

## What I measured

One test job, 18 points, nine parts (bug fixes, a rename, a 30,000-line log count, test writing, 60 notes to sort, an API list). The main chat was Fable 5.2 in every run below. Every run scored 18 out of 18.

| | Runs | Cost | Tokens | Time |
| --- | --- | --- | --- | --- |
| No skill | 5 | $5.62 | 2.12M | 576 s |
| My original skill | 4 | $3.69 | 3.02M | 294 s |
| **This version** (original + lean helper) | 3 | $3.43 | 2.14M | 339 s |

Averages. Every single run is in [docs/all-runs.md](docs/all-runs.md).

What that says, in plain words:

- Against no skill, this version cost about 39% less and finished about 41% sooner. It used about the same number of tokens (1% more).
- My original skill was cheaper in dollars but used 42% more tokens than no skill. I did not know that for eight days. I was calling it a token saving. It was not.
- The lean helper fixed that. Tokens came down 29% against the original.
- Speed against the original is not settled. This version averaged 45 seconds slower, but the runs were on different days and three runs cannot tell.

On small jobs the skill makes no difference worth the name. It uses no helpers and costs about the same as no skill (a few cents more). See [docs/results.md](docs/results.md).

Dollar figures are the cost Claude Code reports at API prices. I am on a subscription, so this is not money I was billed.

## What I am not claiming

- Not that it saves tokens. Against no skill it is level.
- Not that it works the same on your jobs. I tested one large job and four small ones.
- Not that three to five runs prove anything beyond doubt. The ranges are in the results so you can judge.
- Not that it is the best version. A fuller draft used fewer tokens (1.61M) and cost less ($2.53) but was slower (376 s). It is in [tested-versions/](tested-versions/) as `round6-new-v2.md`.

## Install

You need Claude Code.

```
cp -r skills/model-router ~/.claude/skills/
cp agents/router-worker.md ~/.claude/agents/
```

Start a new session. Then:

```
/model-router fix the failing tests, then write docs for every module
```

It can also start by itself on larger mixed jobs, or when you say things like "use cheaper models" or "route this".

## Full disclosure

- [docs/testing.md](docs/testing.md): how it was tested.
- [docs/results.md](docs/results.md): what each round found.
- [docs/all-runs.md](docs/all-runs.md): all 99 runs, including the 30 that died, were stopped or were never scored.
- [docs/mistakes-and-limits.md](docs/mistakes-and-limits.md): what I got wrong and what the tests cannot show.
- [results/runs.csv](results/runs.csv): the same data for a spreadsheet.
- [test-kit/](test-kit/): the main test job, its checker and a solved copy, so you can run it yourself.
- [tested-versions/](tested-versions/): the text of each skill version that was tested and still exists.

The raw run logs are not in the repo. They hold details of my machine and my set-up. The table was made from them by [tools/summarise.py](tools/summarise.py).

## Licence

MIT. See [LICENSE](LICENSE).
