# Plan: how many honest tasks does a threshold need?

Written 2026-12-27, before the second dataset was used. Git shows this file was committed first.

## Question
A monitor's threshold is set so that it flags a target share of honest actions, such as 1%. How many honest tasks does that take before there is at most a 5% chance that the real rate is more than double the target?

## What had already been seen
- **LinuxArena (12 monitors): everything.** An exploratory check on 2026-12-27 found that most monitors need roughly 20 to 40 tasks and that GPT-5.4 needs about 200. The rule below was chosen after seeing that. LinuxArena results are therefore **exploratory**.
- **Length experiment, agent working alone (155 tasks, 4 runs each): partly.** Its spread at 10, 20 and 40 calibration tasks and its clustering by task are already published in that repo. The rule had not been tried on it, and the number of tasks it needs had not been worked out.

## Definitions
- **Inflation (D):** how much noisier the flag rate is than if every action were unrelated. For flags f and actions n in each task, at target rate b: mean((f - b n)^2) / (mean(n) b (1 - b)).
- **m:** honest actions per task, counting every run of that task.
- **Tasks needed:** the smallest number, on a fixed grid, with at most a 5% chance of a real rate above 2b. Tasks are drawn with replacement. The full set of tasks is treated as the truth.

## The rule
- **Theory:** a threshold whose real rate is 2b gets chosen when its sample rate happens to be b or lower. With a normal approximation, tasks = 1.645^2 x 2b(1 - 2b) x D(2b) / (b^2 m), or about 5.4 x D / (b m).
- **Safe version:** tasks = **10** x D(b) / (b m). The 10 is fixed here.

## Test on the second dataset
Use only the runs where the agent worked alone, so task cut-offs cannot carry over. All 155 tasks, all 4 runs.
- **P1 (main):** at a 1% target, setting the threshold on the number of tasks given by the safe rule leaves at most a 5% chance of a real rate above 2%.
- **P2:** at a 1% target, the theory is within a factor of 2 of the tasks actually needed.
- Also reported, with no pass mark: targets of 0.5%, 2% and 5%, and using one run per task instead of four.

If P1 fails, the rule is dropped, and only the spread between monitors is reported.

## Known limits, stated in advance
- One pass on a second dataset is weak support. It has one agent, one monitor and one kind of task.
- D is measured here on every task. In practice it must be guessed from a small pilot, so the error in that guess is reported for LinuxArena.
- Treating the tasks at hand as the truth leaves out how well they represent real use.
