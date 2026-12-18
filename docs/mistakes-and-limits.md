# Mistakes and limits

Kaiser Mace · 18 December 2026

This page is the part most write-ups leave out. Some of these are my mistakes. Some are mistakes Claude made while testing for me. I directed the work, so they are all mine to own.

## Mistakes

**1. I called a dollar saving a token saving.**
From 12 to 18 December I said my skill "saved 34% tokens". It saved 34% in dollars. It used 39% more tokens than no skill. Dollars fell because the helpers ran on a cheaper model. Tokens rose because every helper request carried about 25,000 tokens of tool descriptions. On a subscription it is tokens that run out, not dollars. The number I cared about was the one I was not looking at.

**2. The first test could not show anything.**
Round 1 used a job that took 80 seconds and cost $1.30. There was nothing to hand out. Six runs were spent learning that the test was too small.

**3. I installed a draft on the wrong measure.**
On 11 December I installed a draft that made Haiku the default helper, because it was the cheapest in dollars with full marks. It took twice as long and used twice the tokens. I went back to the original the next day.

**4. Usage limits killed runs in five of six rounds.**
23 runs were cut off by a usage limit. Batches were started without first working out what they would use.

- Round 2: six runs died in six seconds.
- Round 3: five runs died. A draft went untested because of it.
- Round 4: the 5-hour limit went, then the weekly Fable limit. The Opus half of the round was never scored.
- Round 5: the one run it reached was cut off.
- Round 6: 24 Fable sessions were started inside twelve minutes. A whole 5-hour window was gone in about that time, and five of six runs on the second large job were cut off.

After round 6 I set a rule: never more than three Fable runs at once.

**5. Three draft texts were not kept.**
The first cheaper draft, the Haiku draft and the speed draft were overwritten or deleted. Their results are reported. Their wording is gone.

**6. One no-skill run was not clean.**
In round 2 a run with no skill handed work to helper agents of my own that were installed on the machine. It is in the list and marked in the results. It is not in the headline figures.

**7. Time was compared across days.**
The published version was timed on 18 December. The original it is compared with was timed on 12 December. Runs go side by side and share the machine and the plan's rate limits. I cannot say whether the 45-second gap is the skill or the day.

**8. The published version was tested under a test name.**
The three runs used the same two files under the name `router-swap`. After installing them under the real name I checked the files are identical byte for byte. I have not rerun the job under the real name.

## Limits

**Small numbers.** Three to five runs in each group. No statistics were done. Where ranges do not overlap I say so. Where they do, I say it is not settled.

**One large job.** All headline figures come from one 18-point Python job. A second large job was cut off by a usage limit. The job was written to mix hard and routine parts, which is the case the skill is made for.

**The tester wrote the test.** Claude wrote the job, the checker and the skill, and Claude did the runs. The checker is hidden from the run and was shown to score 0 on untouched work and 18 on solved work. That is a real control. It is still not an outside check.

**Fable only.** The main chat was Fable 5.2 in every headline run. One scored run on Opus is not evidence. I have no result for a main chat on Sonnet or Haiku with the skill.

**Quality hit the ceiling.** Almost every run scored full marks with or without the skill. So the test shows the skill did not lose quality on this job. It cannot show whether it would on a harder one.

**Haiku alone was cheapest of all.** With no skill and the main chat on Haiku, the job cost between $0.14 and $1.80 and scored 18, 17, 18, 18. If your main chat can be a cheap model, you may not need a router.

**One machine, one month.** A 32-thread server, Claude Code as it was in December 2026, the Claude 5 models. Prices, limits and the size of an agent's tool list will change. The 25,000 and 4,000 token figures were measured on my set-up and depend on which tools and plugins are installed.

**Triggering.** 19 of 20 test prompts were handled correctly. A plain "spend as little as possible" did not start the skill.

**A line in the skill I do not stand behind.** The skill says not to use Fable for security testing because it "may refuse", and to send that work to Opus. Every model has safety checks. That line should not be read as a way round them. It is on my list to reword.

**Not reviewed.** No person or firm outside the project has read the skill, the tests or these pages.

## What I would do differently

- Decide what "saving" means before the first run, and count tokens from day one.
- Size the test before running it.
- Work out what a batch will use before starting it, and cap what runs at once.
- Keep every version that gets tested.
- Time the things being compared in the same hour.
