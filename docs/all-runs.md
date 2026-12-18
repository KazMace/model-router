# All runs

Made by `tools/summarise.py` from the raw run logs. 99 runs: 69 complete, 30 not. Nothing is left out.

- **Round**: the test round (see [results.md](results.md)).
- **Kit**: the test job. A is the main 18-point job. The others are small.
- **Main**: the model of the main chat.
- **Arm**: which skill version the run used (see the table in [testing.md](testing.md)). `none` and `without` mean no skill.
- **Tokens**: input, output, cache read and cache write, added over every model the run used, in millions.
- **Cost**: what Claude Code reports at API prices, in US dollars.
- **Secs**: wall time measured by the run script. Round 1 did not record it per run.
- **Helpers**: count x agent type : model : effort.

A run marked "cut off by usage limit" hit my plan's limit. Its score, cost and tokens are shown as recorded but they are not results and are not in any average.

| Round | Run | Kit | Main | Arm | Status | Score | Cost | Secs | Tokens (M) | By model | Helpers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | with-1 | small | fable | with | complete | 4/4 | $1.40 | - | 0.56 | fable=0.46 sonnet=0.10 | 1xdefault:sonnet:medium |
| 1 | with-2 | small | fable | with | complete | 4/4 | $1.30 | - | 0.62 | fable=0.40 sonnet=0.22 | 1xdefault:sonnet:medium |
| 1 | with-3 | small | fable | with | complete | 4/4 | $1.32 | - | 0.53 | fable=0.39 sonnet=0.14 | 1xdefault:sonnet:medium |
| 1 | without-1 | small | fable | without | complete | 4/4 | $1.51 | - | 0.37 | fable=0.37 | - |
| 1 | without-2 | small | fable | without | complete | 4/4 | $1.22 | - | 0.35 | fable=0.35 | - |
| 1 | without-3 | small | fable | without | complete | 4/4 | $1.27 | - | 0.33 | fable=0.33 | - |
| 2 | haikusolo-1 | A | haiku | haikusolo | complete | 18/18 | $0.22 | 356 | 4.56 | haiku=4.56 | 3xgeneral-purpose:inherit:- |
| 2 | haikusolo-2 | A | haiku | haikusolo | complete | 17/18 | $0.56 | 208 | 3.80 | haiku=3.26 sonnet=0.55 | 2xgeneral-purpose:sonnet:- |
| 2 | haikusolo-3 | A | haiku | haikusolo | complete | 18/18 | $1.80 | 915 | 3.86 | haiku=2.11 sonnet=1.75 | 8xdefault:sonnet:- |
| 2 | haikusolo-4 | A | haiku | haikusolo | complete | 18/18 | $0.14 | 218 | 4.17 | haiku=4.17 | 7xdefault:inherit:- |
| 2 | new-1 | A | fable | new | complete | 18/18 | $3.68 | 330 | 3.65 | fable=1.37 haiku=0.43 sonnet=1.85 | 1xdefault:haiku:low 1xdefault:haiku:medium 1xdefault:sonnet:low 4xdefault:sonnet:medium |
| 2 | new-2 | A | fable | new | complete | 18/18 | $2.37 | 535 | 4.63 | fable=1.34 haiku=3.28 | 3xdefault:haiku:low 5xdefault:haiku:medium |
| 2 | new-3 | A | fable | new | complete | 18/18 | $2.90 | 731 | 6.79 | fable=2.05 haiku=4.74 | 3xdefault:haiku:low 5xdefault:haiku:medium |
| 2 | new-4 | A | fable | new | complete | 18/18 | $2.22 | 844 | 7.71 | fable=1.52 haiku=6.19 | 3xdefault:haiku:low 5xdefault:haiku:medium |
| 2 | none-1 | A | fable | none | complete | 18/18 | $5.81 | 473 | 5.06 | fable=2.02 opus=0.57 sonnet=2.46 | 2xcoder-opus:inherit:- 3xcoder-sonnet:inherit:- |
| 2 | none-2 | A | fable | none | complete | 18/18 | $6.60 | 746 | 2.88 | fable=2.88 | - |
| 2 | old-1 | A | fable | old | complete | 18/18 | $5.00 | 207 | 3.59 | fable=1.11 sonnet=2.48 | 14xcoder-sonnet:sonnet:medium 3xdefault:sonnet:medium |
| 2 | old-2 | A | fable | old | complete | 18/18 | $3.97 | 452 | 2.90 | fable=1.35 sonnet=1.55 | 6xdefault:sonnet:medium |
| 2 | old-3 | A | fable | old | complete | 18/18 | $4.10 | 383 | 2.64 | fable=1.35 sonnet=1.29 | 7xdefault:sonnet:medium |
| 2 | sonnetsolo-1 | A | sonnet | sonnetsolo | complete | 18/18 | $2.77 | 251 | 4.34 | opus=0.31 sonnet=4.04 | 1xcoder-opus:inherit:- 2xcoder-sonnet:inherit:- 2xgeneral-purpose:inherit:- |
| 2 | sonnetsolo-2 | A | sonnet | sonnetsolo | stopped (exit 143) | 18/18 | $2.43 | 989 | 4.35 | sonnet=4.35 | 3xcoder-sonnet:inherit:- 2xgeneral-purpose:inherit:- |
| 2 | new-2 | A | fable | new | cut off by usage limit | 0/18 | $0.44 | 7 | 0.04 | fable=0.04 | - |
| 2 | new-3 | A | fable | new | cut off by usage limit | 0/18 | $0.44 | 6 | 0.04 | fable=0.04 | - |
| 2 | new-4 | A | fable | new | cut off by usage limit | 0/18 | $0.44 | 7 | 0.04 | fable=0.04 | - |
| 2 | none-2 | A | fable | none | cut off by usage limit | 0/18 | $0.39 | 7 | 0.04 | fable=0.04 | - |
| 2 | old-2 | A | fable | old | cut off by usage limit | 0/18 | $0.42 | 6 | 0.04 | fable=0.04 | - |
| 2 | old-3 | A | fable | old | cut off by usage limit | 0/18 | $0.42 | 7 | 0.04 | fable=0.04 | - |
| 3 | fast-1 | A | fable | fast | complete | 18/18 | $2.61 | 292 | 7.41 | fable=1.88 haiku=5.52 | 1xdefault:haiku:low 16xdefault:haiku:medium |
| 3 | fast-2 | A | fable | fast | complete | 18/18 | $3.03 | 508 | 7.52 | fable=2.19 haiku=5.34 | 16xdefault:haiku:medium |
| 3 | fast-3 | A | fable | fast | complete | 18/18 | $3.02 | 315 | 6.70 | fable=1.84 haiku=4.86 | 16xdefault:haiku:medium |
| 3 | new-5 | A | fable | new | complete | 18/18 | $1.90 | 436 | 4.65 | fable=1.16 haiku=3.48 | 3xdefault:haiku:low 4xdefault:haiku:medium |
| 3 | new-6 | A | fable | new | complete | 18/18 | $1.92 | 453 | 4.00 | fable=1.11 haiku=2.88 | 3xdefault:haiku:low 3xdefault:haiku:medium |
| 3 | fast-4 | A | fable | fast | cut off by usage limit | 0/18 | $0.46 | 6 | 0.04 | fable=0.04 | - |
| 3 | fast-5 | A | fable | fast | cut off by usage limit | 0/18 | $0.46 | 6 | 0.04 | fable=0.04 | - |
| 3 | fast-6 | A | fable | fast | cut off by usage limit | 0/18 | $0.46 | 6 | 0.04 | fable=0.04 | - |
| 3 | new-7 | A | fable | new | cut off by usage limit | 0/18 | $0.44 | 6 | 0.04 | fable=0.04 | - |
| 3 | new-8 | A | fable | new | cut off by usage limit | 0/18 | $0.44 | 6 | 0.04 | fable=0.04 | - |
| 4 | A-fable-none-1 | A | fable | none | complete | 18/18 | $5.47 | 665 | 2.15 | fable=2.15 | - |
| 4 | A-fable-none-2 | A | fable | none | complete | 18/18 | $5.78 | 540 | 2.35 | fable=2.35 | - |
| 4 | A-fable-none-3 | A | fable | none | complete | 18/18 | $5.77 | 645 | 2.22 | fable=2.22 | - |
| 4 | A-fable-none-4 | A | fable | none | complete | 18/18 | $5.41 | 466 | 1.99 | fable=1.99 | - |
| 4 | A-fable-old-1 | A | fable | old | complete | 18/18 | $3.38 | 255 | 2.52 | fable=0.79 sonnet=1.73 | 5xdefault:sonnet:medium |
| 4 | A-fable-old-2 | A | fable | old | complete | 18/18 | $3.70 | 272 | 2.90 | fable=1.17 sonnet=1.74 | 1xdefault:sonnet:low 4xdefault:sonnet:medium |
| 4 | A-fable-old-3 | A | fable | old | complete | 18/18 | $3.83 | 235 | 3.65 | fable=2.27 sonnet=1.38 | 4xdefault:sonnet:medium |
| 4 | A-fable-old-4 | A | fable | old | complete | 18/18 | $3.84 | 412 | 2.99 | fable=1.38 sonnet=1.60 | 5xdefault:sonnet:medium |
| 4 | A-opus-none-1 | A | opus | none | killed, no result | - | - | - | - | - | 2xcoder-opus:inherit:- |
| 4 | A-opus-none-2 | A | opus | none | finished, never scored | - | $3.13 | - | 2.86 | opus=2.86 | 1xcoder-opus:inherit:- 1xgeneral-purpose:inherit:- |
| 4 | A-opus-none-3 | A | opus | none | finished, never scored | - | $2.82 | - | 3.04 | opus=3.04 | 1xcoder-opus:inherit:- |
| 4 | A-opus-old-1 | A | opus | old | finished, never scored | - | $2.97 | - | 3.45 | opus=2.47 sonnet=0.98 | 1xgeneral-purpose:opus:high 1xgeneral-purpose:opus:medium 4xgeneral-purpose:sonnet:medium |
| 4 | A-opus-old-2 | A | opus | old | finished, never scored | - | $2.58 | - | 3.60 | opus=2.47 sonnet=1.13 | 4xdefault:sonnet:medium |
| 4 | A-opus-old-3 | A | opus | old | complete | 18/18 | $2.32 | 172 | 2.67 | opus=1.62 sonnet=1.06 | 1xdefault:opus:medium 4xdefault:sonnet:medium |
| 4 | C-opus-none-1 | C | opus | none | complete | 1/1 | $0.36 | 17 | 0.15 | opus=0.15 | - |
| 4 | C-opus-none-2 | C | opus | none | complete | 1/1 | $0.36 | 18 | 0.15 | opus=0.15 | - |
| 4 | C-opus-none-3 | C | opus | none | complete | 1/1 | $0.36 | 18 | 0.15 | opus=0.15 | - |
| 4 | C-opus-old-1 | C | opus | old | complete | 1/1 | $0.37 | 17 | 0.16 | opus=0.16 | - |
| 4 | C-opus-old-2 | C | opus | old | complete | 1/1 | $0.37 | 17 | 0.16 | opus=0.16 | - |
| 4 | C-opus-old-3 | C | opus | old | complete | 1/1 | $0.37 | 16 | 0.16 | opus=0.16 | - |
| 4 | C-fable-none-1 | C | fable | none | cut off by usage limit | 0/1 | $0.40 | - | 0.04 | fable=0.04 | - |
| 4 | C-fable-none-2 | C | fable | none | cut off by usage limit | 0/1 | $0.40 | - | 0.04 | fable=0.04 | - |
| 4 | C-fable-none-3 | C | fable | none | cut off by usage limit | 0/1 | $0.00 | - | 0.00 | - | - |
| 4 | C-fable-old-1 | C | fable | old | cut off by usage limit | 0/1 | $0.00 | - | 0.00 | - | - |
| 4 | C-fable-old-2 | C | fable | old | cut off by usage limit | 0/1 | $0.00 | - | 0.00 | - | - |
| 4 | C-fable-old-3 | C | fable | old | cut off by usage limit | 0/1 | $0.00 | - | 0.00 | - | - |
| 5 | A-opus-none-1 | A | opus | none | finished, never scored | - | $2.06 | - | 1.88 | opus=1.88 | 2xcoder-opus:inherit:- 1xgeneral-purpose:inherit:- |
| 5 | A-opus-none-1 | A | opus | none | cut off by usage limit | - | $2.70 | - | 2.20 | opus=2.20 | 1xclaude:inherit:- 1xcoder-opus:inherit:- |
| 6 | A-fable-new-1 | A | fable | new | complete | 18/18 | $3.17 | 485 | 2.09 | fable=1.21 haiku=0.10 opus=0.27 sonnet=0.51 | 1xrouter-worker:haiku:low 1xrouter-worker:opus:high 1xrouter-worker:opus:medium 1xrouter-worker:sonnet:low 2xrouter-worker:sonnet:medium |
| 6 | A-fable-new-2 | A | fable | new | complete | 18/18 | $2.15 | 323 | 1.13 | fable=0.36 opus=0.09 sonnet=0.68 | 1xrouter-worker:opus:medium 1xrouter-worker:sonnet:low 2xrouter-worker:sonnet:medium |
| 6 | A-fable-new-3 | A | fable | new | complete | 18/18 | $2.37 | 331 | 1.17 | fable=0.50 sonnet=0.67 | 1xrouter-worker:sonnet:low 3xrouter-worker:sonnet:medium |
| 6 | A-fable-new-4 | A | fable | new | complete | 18/18 | $2.45 | 279 | 1.61 | fable=0.62 sonnet=0.99 | 1xrouter-worker:sonnet:low 3xrouter-worker:sonnet:medium |
| 6 | A-fable-new-5 | A | fable | new | complete | 18/18 | $2.63 | 368 | 1.55 | fable=0.59 opus=0.10 sonnet=0.87 | 1xrouter-worker:opus:medium 1xrouter-worker:sonnet:low 3xrouter-worker:sonnet:medium |
| 6 | A-fable-new-6 | A | fable | new | complete | 18/18 | $2.51 | 482 | 1.68 | fable=0.45 sonnet=1.23 | 1xrouter-worker:sonnet:low 3xrouter-worker:sonnet:medium |
| 6 | A-fable-noagent-1 | A | fable | noagent | complete | 18/18 | $2.92 | 434 | 2.03 | fable=0.51 sonnet=1.52 | 1xgeneral-purpose:sonnet:high 1xgeneral-purpose:sonnet:low 2xgeneral-purpose:sonnet:medium |
| 6 | A-fable-noagent-2 | A | fable | noagent | complete | 18/18 | $2.77 | 350 | 2.03 | fable=0.55 sonnet=1.48 | 1xgeneral-purpose:sonnet:high 3xgeneral-purpose:sonnet:medium |
| 6 | A-fable-none-1 | A | fable | none | complete | 18/18 | $5.65 | 565 | 1.90 | fable=1.90 | - |
| 6 | A-fable-swap-1 | A | fable | swap | complete | 18/18 | $3.17 | 280 | 1.86 | fable=1.15 sonnet=0.71 | 5xrouter-worker:sonnet:medium |
| 6 | A-fable-swap-2 | A | fable | swap | complete | 18/18 | $3.52 | 351 | 2.30 | fable=1.62 haiku=0.12 sonnet=0.56 | 2xrouter-worker:haiku:low 8xrouter-worker:sonnet:medium |
| 6 | A-fable-swap-3 | A | fable | swap | complete | 18/18 | $3.60 | 386 | 2.25 | fable=1.43 sonnet=0.81 | 6xrouter-worker:sonnet:medium |
| 6 | B-fable-new-1 | B | fable | new | cut off by usage limit | 20/20 | $2.01 | 246 | 1.04 | fable=0.55 haiku=0.03 opus=0.16 sonnet=0.30 | 1xrouter-worker:haiku:low 1xrouter-worker:opus:high 1xrouter-worker:sonnet:high 2xrouter-worker:sonnet:medium |
| 6 | B-fable-new-2 | B | fable | new | complete | 20/20 | $1.69 | 133 | 0.78 | fable=0.38 haiku=0.06 opus=0.10 sonnet=0.24 | 1xrouter-worker:haiku:low 1xrouter-worker:opus:medium 1xrouter-worker:sonnet:high 1xrouter-worker:sonnet:low 2xrouter-worker:sonnet:medium |
| 6 | B-fable-new-3 | B | fable | new | cut off by usage limit | 18/20 | $1.89 | 231 | 0.95 | fable=0.42 haiku=0.01 opus=0.18 sonnet=0.34 | 1xrouter-worker:haiku:low 1xrouter-worker:opus:high 1xrouter-worker:sonnet:high 3xrouter-worker:sonnet:medium |
| 6 | B-fable-none-1 | B | fable | none | cut off by usage limit | 17/20 | $2.42 | 238 | 0.61 | fable=0.61 | - |
| 6 | B-fable-none-2 | B | fable | none | cut off by usage limit | 16/20 | $2.21 | 231 | 0.48 | fable=0.48 | - |
| 6 | B-fable-none-3 | B | fable | none | cut off by usage limit | 17/20 | $2.57 | 292 | 0.54 | fable=0.54 | - |
| 6 | C-fable-new-1 | C | fable | new | complete | 1/1 | $0.53 | 14 | 0.17 | fable=0.17 | - |
| 6 | C-fable-new-2 | C | fable | new | complete | 1/1 | $0.53 | 15 | 0.17 | fable=0.17 | - |
| 6 | C-fable-new-3 | C | fable | new | complete | 1/1 | $0.53 | 17 | 0.17 | fable=0.17 | - |
| 6 | C-fable-new-4 | C | fable | new | complete | 1/1 | $0.51 | 15 | 0.13 | fable=0.13 | - |
| 6 | C-fable-none-1 | C | fable | none | complete | 1/1 | $0.47 | 15 | 0.12 | fable=0.12 | - |
| 6 | C-fable-none-2 | C | fable | none | complete | 1/1 | $0.47 | 16 | 0.12 | fable=0.12 | - |
| 6 | H-fable-new-1 | H | fable | new | complete | 10/10 | $0.62 | 24 | 0.18 | fable=0.18 | - |
| 6 | H-fable-new-2 | H | fable | new | complete | 10/10 | $0.66 | 30 | 0.18 | fable=0.18 | - |
| 6 | H-fable-new-3 | H | fable | new | complete | 10/10 | $0.67 | 29 | 0.18 | fable=0.18 | - |
| 6 | H-fable-none-1 | H | fable | none | complete | 10/10 | $0.62 | 27 | 0.17 | fable=0.17 | - |
| 6 | H-fable-none-2 | H | fable | none | complete | 10/10 | $0.61 | 26 | 0.17 | fable=0.17 | - |
| 6 | T-fable-new-1 | T | fable | new | complete | 8/8 | $0.69 | 41 | 0.13 | fable=0.13 | - |
| 6 | T-fable-new-2 | T | fable | new | complete | 8/8 | $0.68 | 39 | 0.13 | fable=0.13 | - |
| 6 | T-fable-new-3 | T | fable | new | complete | 8/8 | $0.70 | 44 | 0.13 | fable=0.13 | - |
| 6 | T-fable-none-1 | T | fable | none | complete | 8/8 | $0.69 | 47 | 0.13 | fable=0.13 | - |
| 6 | T-fable-none-2 | T | fable | none | complete | 8/8 | $0.68 | 44 | 0.13 | fable=0.13 | - |
