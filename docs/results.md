# Results, round by round

Kaiser Mace · 18 December 2026

Six rounds, 99 runs, 69 of them complete. The 99 runs add up to $187.99 at API prices and about 168 million tokens. Every run is listed in [all-runs.md](all-runs.md). This page says what each round was for and what it found.

Averages below use complete runs only. The range is in brackets.

## Round 1, 10 December: the job was too small

Three runs with my original skill, three without, on a 4-point job. Main chat Fable.

| | Score | Cost | Tokens |
| --- | --- | --- | --- |
| With the skill | 4/4, 4/4, 4/4 | $1.34 ($1.30 to $1.40) | 0.57M (0.53 to 0.62) |
| Without | 4/4, 4/4, 4/4 | $1.33 ($1.22 to $1.51) | 0.35M (0.33 to 0.37) |

Each run took between 70 and 90 seconds by my notes. The script did not record time per run.

Finding: no difference in cost. The job was over before the skill could matter. I did not look at tokens at the time. They were already higher with the skill.

## Round 2, 10 and 11 December: a bigger job, and cheaper drafts

The 18-point job (kit A) was built for this round. Main chat Fable unless stated.

| Arm | Runs | Score | Cost | Tokens | Time |
| --- | --- | --- | --- | --- | --- |
| No skill | 2 | 18/18 both | $6.21 ($5.81 to $6.60) | 3.97M (2.88 to 5.06) | 610 s (473 to 746) |
| Original skill | 3 | 18/18 all | $4.36 ($3.97 to $5.00) | 3.04M (2.64 to 3.59) | 347 s (207 to 452) |
| First cheaper draft | 1 | 18/18 | $3.68 | 3.65M | 330 s |
| Second draft, Haiku helpers | 3 | 18/18 all | $2.50 ($2.22 to $2.90) | 6.38M (4.63 to 7.71) | 703 s (535 to 844) |
| No skill, main chat on Haiku | 4 | 18, 17, 18, 18 | $0.68 ($0.14 to $1.80) | 4.10M (3.80 to 4.56) | 424 s (208 to 915) |
| No skill, main chat on Sonnet | 1 | 18/18 | $2.77 | 4.34M | 251 s |

Notes:

- Six runs died in about 6 seconds when my usage limit ran out on 10 December. They were rerun the next day. Both sets are in the run list.
- One no-skill run (`none-1`) handed work to helper agents of my own that were on the machine. It is not a clean no-skill run. The other (`none-2`) used no helpers.
- A second Sonnet-only run scored 18/18 but was stopped by the script after 989 seconds, so it is not counted.
- Haiku alone did the whole job for cents in two runs. In another it dropped a point, and in another it called Sonnet helpers and cost $1.80.

Finding at the time: the Haiku draft was the cheapest in dollars with full marks, so I installed it on 11 December. What I missed: it used about twice the tokens of the original and took twice as long.

## Round 3, 11 December: trying to make the Haiku draft faster

| Arm | Runs | Score | Cost | Tokens | Time |
| --- | --- | --- | --- | --- | --- |
| Speed draft (one Haiku helper per file) | 3 | 18/18 all | $2.89 ($2.61 to $3.03) | 7.21M (6.70 to 7.52) | 372 s (292 to 508) |
| Installed Haiku draft, same hour | 2 | 18/18 both | $1.91 ($1.90 to $1.92) | 4.33M (4.00 to 4.65) | 444 s (436 to 453) |

Five more runs of a second speed draft died at the usage limit. That draft was never tested.

Finding: sixteen helpers were faster but about 50% dearer. Not good enough. On 12 December I went back to my original skill because it was the fastest.

## Round 4, 12 December: checking the original skill's claims properly

Four runs with the original, four without, kit A, Fable, started together.

| Arm | Runs | Score | Cost | Tokens | Time |
| --- | --- | --- | --- | --- | --- |
| No skill | 4 | 18/18 all | $5.61 ($5.41 to $5.78) | 2.18M (1.99 to 2.35) | 579 s (466 to 665) |
| Original skill | 4 | 18/18 all | $3.69 ($3.38 to $3.84) | 3.02M (2.52 to 3.65) | 294 s (235 to 412) |

The skill was 34% cheaper and 49% faster, and the ranges do not overlap. It also used 39% more tokens (42% against all five no-skill runs from rounds 4 and 6). I recorded the first two and not the third.

Tiny job (kit C, one bug), main chat Opus, three runs each: all fixed. With the skill $0.37 and 16 to 17 seconds, without $0.36 and 17 to 18 seconds. The skill used no helpers.

Trigger test, main chat Opus: 19 of 20 prompts handled correctly. The miss was "I want to spend as little as possible on this: ...", which should have started the skill and did not.

Cut short: my 5-hour limit ran out, and then my weekly Fable limit. Six Fable runs on kit C died. Five Opus runs on kit A finished or were killed without ever being scored. One Opus run with the skill was scored: 18/18, $2.32, 172 seconds. One run proves nothing about Opus.

## Round 5, 18 December: one at a time, stopped

A slower, cleaner design: one run at a time, with a reading of my plan's limits before and after each. It got no further than the first run, which was tried twice: one attempt was cut off by a usage limit and the other was never scored. No results.

## Round 6, 18 December: tokens

I set a new goal: save tokens, not dollars. The recount of round 4 showed why the original used more. Each standard helper agent carries about 25,000 tokens of tool descriptions on every request. A lean helper with six tools carries about 4,000.

Kit A, Fable:

| Arm | Runs | Score | Cost | Tokens | Time |
| --- | --- | --- | --- | --- | --- |
| No skill | 1 | 18/18 | $5.65 | 1.90M | 565 s |
| Token draft v1 | 3 | 18/18 all | $2.56 ($2.15 to $3.17) | 1.46M (1.13 to 2.09) | 380 s (323 to 485) |
| Token draft v2 | 3 | 18/18 all | $2.53 ($2.45 to $2.63) | 1.61M (1.55 to 1.68) | 376 s (279 to 482) |
| Token draft v2 without the lean helper | 2 | 18/18 both | $2.84 ($2.77 to $2.92) | 2.03M (2.03 to 2.03) | 392 s (350 to 434) |
| **Published version** (original + lean helper) | 3 | 18/18 all | $3.43 ($3.17 to $3.60) | 2.14M (1.86 to 2.30) | 339 s (280 to 386) |

Small jobs, Fable, draft v3 or v4 against no skill:

| Kit | With the draft | Without |
| --- | --- | --- |
| C (1 point) | 4 runs, all 1/1, $0.53, 0.16M, 15 s | 2 runs, both 1/1, $0.47, 0.12M, 16 s |
| H (10 points) | 3 runs, all 10/10, $0.65, 0.18M, 28 s | 2 runs, both 10/10, $0.61, 0.17M, 26 s |
| T (8 points) | 3 runs, all 8/8, $0.69, 0.13M, 41 s | 2 runs, both 8/8, $0.69, 0.13M, 46 s |

No helpers were used in any of these. The draft costs a few cents more on a tiny job and nothing on the others. These runs used the fuller draft, not the published version. I expect the published version to behave the same, because the original did in round 4, but I have not run it on the small jobs.

Trigger test, main chat Fable, draft v4: 19 of 20. The same prompt missed.

Kit B (a second large job, 20 points): three runs each were started. Five of the six were cut off when my usage limit ran out. The one that finished was a draft run: 20/20, $1.69, 0.78M tokens, 133 seconds. There is no comparison to make. The cut-off runs still got scores of 16 to 20 from the checker on whatever was done by then. Those are in the run list and they are not results.

### Why I published the middle version

The fuller draft (v2) is cheaper and lighter. The original is faster. I asked for one version, not two modes, and I value speed. So the last test changed one thing only: the original skill, with the helper swapped for the lean one.

Against the original (round 4): tokens down 29%, cost down 7%, time up 15%. The time gap is inside the original's own spread (235 to 412 seconds) and the two sets were run six days apart, so I do not know if it is real.

Against no skill (five runs, rounds 4 and 6): cost down 39%, time down 41%, tokens level.
