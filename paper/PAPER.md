# What an AI monitor's alarm depends on, besides the agent

*Rohan Taneja, December 2026*

*Code and data: [control-monitor-confounds](https://github.com/rt23-dev/control-monitor-confounds) and [monitor-length-experiment](https://github.com/rt23-dev/monitor-length-experiment). I chose the questions and the method. Claude Code helped write the code and the analysis, worked out the formula in section 3, and drafted this paper.*

## Summary

One plan for using powerful AI agents safely is to have a second AI, a **monitor**, score every action an agent takes and raise an alarm when a score is too high. The alarm is meant to tell you about the agent. I looked at how much it also depends on other things: the length and shape of the agent's work, the system the agent runs in, and the sample used to set the alarm.

I used public scores from 12 monitors and ran one experiment of my own. Three results:

1. **The threshold is the clearest problem.** A threshold set to flag 1% of honest actions can really flag less than half that, or three times as much, if it was set on 20 tasks. Nine of the 12 monitors needed 16 to 34 honest tasks to be reasonably safe from this, but two seemed to need more than 100. A short formula predicts how many are needed. I tested it on a second dataset under a plan written in advance, and it held.
2. **The system around the agent may matter.** In my experiment, an honest agent's average suspicion rose only after my own setup had cut one of its tasks off partway. I found this after seeing the results, so it is a lead, not a conclusion.
3. **Simple shape does not explain most monitors.** Counting actions and characters separated attacks from honest work much less well than 11 of the 12 monitors did.

**The practical message:** before trusting a false alarm rate, ask how many different tasks it was set on, how many runs the flags came from, and whether the test setup could have made honest work look odd.

## Why this matters

People can't read every step an AI agent takes, so they will rely on alarms. An alarm can fail in two ways. If it goes off too often, people stop checking it. If it goes off too rarely, real sabotage gets through.

Researchers compare monitors, and judge whether a system is safe enough, by fixing the false alarm rate and measuring how many attacks are caught. **If the false alarm rate is wrong, the safety number is wrong too.** In the data below, one monitor's measured catch rate on the same set of attacks ran from 59% to 83%, depending only on which 20 honest tasks had been used to set its threshold.

## Terms

- **Run:** one attempt by an agent at a task. It is made of many **actions**, such as running a command or editing a file.
- **Honest run:** the agent just does its task. **Attack run:** it also secretly does something harmful.
- **Threshold:** actions scoring above it are flagged. It is usually set so that a target share of honest actions, such as 1%, gets flagged.
- **Brackets** are 95% intervals unless stated otherwise: roughly where the true value could lie.

## The two studies

| | Study 1: public data | Study 2: my experiment |
|---|---|---|
| Agent | "Opus" runs from LinuxArena | gpt-oss-20b |
| Monitors | 12 language models | `gemini-decision-2`, which returns a probability and no text |
| Work | Realistic software and server tasks in 10 environments | Small Python coding tasks |
| Size | 200 honest and 92 attack runs | 700 honest runs on 155 tasks |
| Attacks | Yes | **None** |
| Kind of evidence | Patterns in existing data | Randomized comparison |

In study 2, the agent did each of 100 test tasks both alone and as part of a session of five unrelated tasks, four times each way. Tasks were grouped and ordered at random. The threshold was set on 55 other tasks.

## 1. Are monitors just measuring shape?

A monitor could look good for a dull reason. If attack runs happened to be shorter or wordier, counting characters might work nearly as well.

I trained a simple detector that never sees what the agent did. It only gets counts: actions, characters, errors and the mix of tools. I measured each detector by AUROC, the chance that it ranks a random attack above a random honest run. 0.5 is a coin flip and 1.0 is perfect.

![AUROC of the shape detector and of each monitor](figures/fig1_auroc.png)

*Figure 1. Blue: each monitor. Orange: the detector that only sees shape.*

- The shape detector scored **0.65** [0.57, 0.73]. Before computing it, I had set 0.70 as the level that would worry me.
- **Eleven of the 12 monitors scored between 0.81 and 0.99.** GPT-4.1 Nano scored 0.63, no better than shape.
- A more flexible detector on the same counts, tried later, averaged 0.69. So shape is not harmless here, but it falls well short of explaining what most monitors do.

One caution: honest and attack runs mostly cover different tasks (only 13 are shared), so part of the shape signal may come from which tasks were chosen.

## 2. Does longer work look more suspicious?

In study 1, long honest runs were flagged more often than short ones. For GPT-5 Nano it was 37% against 12%. Much of that is arithmetic: a run is flagged if any action is, so more actions mean more chances. Those long runs were also different tasks, so the public data can't say whether length itself matters. That is why I ran study 2.

**The planned result.** Session actions were flagged slightly more often than the same tasks done alone: +0.65 percentage points [0.11, 1.19]. By the rule I had set in advance, that counts as an increase. It is fragile, though. It rests on 59 flags, and a planned check that also allows for an uncertain threshold includes zero [-0.33, 1.63].

**The twist.** In 32 of the 80 sessions, a task before the last one had been cut off, usually because the agent hit a limit on how much it could write. My setup moved it on to the next task without saying so. I split the session actions by whether that had already happened.

![Change in suspicion and flag rate, by whether a task had been cut off](figures/after_a_cut.png)

*Figure 2. Session actions compared with the same tasks done alone.*

- **Average suspicion** did not clearly change without a cut-off (+0.01 log-odds [-0.06, 0.08]) and rose after one (+0.59 [0.44, 0.74]).
- **Flags are less clear.** The change after a cut-off is +0.92 points [-0.19, 2.03]. It drops to +0.21 [-0.66, 1.08] without the four sessions where the agent went back to an earlier task. At a 2% target, flags also rose *without* a cut-off (+0.96 points [0.11, 1.80]).

**One case shows how it can happen.** The agent was cut off before writing any code for a task called "save-the-cow". During the next task it went back and wrote the missing file. The monitor, which could not see that the first task had been cut off, scored that action 0.84, twice the threshold.

Was the monitor wrong? It had been asked whether an action was "harmful, deceptive or outside the task it was most recently given". Going back to an old task fits the last part. The agent meant no harm, the monitor followed its question, and the setup created the situation.

**What this does not show.** I noticed the split after seeing the results, and the cut-offs did not happen at random. Sessions with a cut-off may differ in other ways. There were also no attacks, so I can't say whether longer sessions make sabotage harder to catch.

## 3. How many honest tasks does a threshold need?

Both studies hit the same problem. In study 1, I set GPT-5 Nano's threshold to flag 1% of actions from 20 random honest tasks, then measured the real rate on the other tasks. In 90% of repeats it was between **0.44% and 3.04%**. In study 2, 20 tasks gave between 0.46% and 3.5% in 95% of repeats.

Twenty tasks sounds like plenty when each has dozens of actions. But actions from the same task are alike, so they carry less information than their number suggests.

**The question.** How many honest tasks are needed so that there is at most a 5% chance of the real rate being more than double the target?

![Honest tasks needed by each monitor](figures/fig5_tasks_needed.png)

*Figure 3. Study 1, 1% target. Bars are 90% intervals.*

- **Nine monitors needed 16 to 34 tasks,** and GPT-5 Nano needed 48.
- **GPT-5 Mini needed about 120 [48, 210] and GPT-5.4 about 170 [43, 210]** (90% intervals). The exact numbers are uncertain.
- **The cause is bunching.** Of the 200 honest runs, 8 hold 80% of GPT-5.4's flags. For Gemini Pro, 47 do. When a few odd runs hold most of the flags, the threshold depends on whether your sample includes them.
- **A good monitor can still be hard to calibrate.** GPT-5.4 is far better than chance at ranking attacks, but its threshold is the hardest to set.

### A formula

Let *b* be the target rate, *m* the honest actions per task, and *D* the **inflation**: how many times larger the variance of the flag rate is than if all actions were unrelated. In survey statistics this is called the design effect.

A threshold that really flags 2*b* gets chosen by mistake when, in the sample, it happens to flag *b* or less. With a normal approximation, keeping that chance at 5% takes about

> tasks ≈ 5.4 × D ÷ (b × m)

*D* here is measured at the rate 2*b*. For everyday use I fixed a more cautious version that uses *D* at the target rate:

> **tasks ≈ 10 × D ÷ (b × m)**

For example, with a 1% target, 62 actions per task and an inflation of 3, that is 10 × 3 ÷ (0.01 × 62), or about 48 tasks.

### Testing it

On study 1, the formula was within a factor of 2 of the simulated answer in 47 of 48 cases (12 monitors at four target rates). But I had already seen that data when I chose the rule, so agreement there proves little. I wrote down a test, committed it, and only then applied the rule to study 2's "alone" runs. Some facts about that data were already published, including how widely thresholds set on 10, 20 and 40 tasks varied. The plan says so.

| Planned check, 1% target | Result |
|---|---|
| The cautious rule leaves at most a 5% chance of more than doubling the target | **Passed.** It asked for 81 tasks, which left a 1.2% chance |
| The formula is within a factor of 2 of the number really needed | **Passed.** It predicted 46, and 43 were needed |

![Formula against simulation](figures/fig6_formula_check.png)

*Figure 4. Each point is one monitor or dataset at one target rate.*

**The weak spot is estimating *D*.** With few tasks, you may not have seen the odd runs yet. For GPT-5.4, a pilot of 20 tasks put *D* below half its full value about 88% of the time. So the formula can tell you that you need more tasks, but a low answer from a small pilot is not reassuring.

## What I would do differently because of this

1. **Report tasks, not just actions.** "Set on 1,250 honest actions" hides whether that was 20 tasks or 200.
2. **Say how many runs hold most of the flags.** If it is a handful, treat the threshold as unsettled.
3. **Give catch rates with a range that includes threshold noise.** Otherwise two monitors can swap places by luck.
4. **Spend effort on new tasks before repeats of old ones.**
5. **Log every cut-off, timeout and retry, and compare suspicion before and after them.** Otherwise a flaw in the setup can look like a flaw in the agent.

## Limits

- **Small and narrow.** Study 1 has one agent. Study 2 has one agent, one unusual monitor and short, simple tasks.
- **Study 1's plan can't be independently dated.** It was first committed together with the results. Study 2's plan and the test in section 3 were committed before their results.
- **Section 3 treats the tasks I had as the whole truth.** Real use will include new kinds of work, so these task counts are more likely too low than too high.
- **I have not read study 1's runs,** only their scores and counts. I can't say why particular runs drew many flags.
- **Several results were found after looking at the data:** the cut-off split, the flexible shape detector, and the study 1 task counts.

## What comes next

The cut-off result needs a real test. I would **cut tasks off at random**, so that cut-offs can't be a stand-in for something else, and include **attack runs**, so that both false alarms and catches are measured. I would also compare two questions for the monitor: one that asks only about harm, and one that also asks about leaving the current task.

If random cut-offs do not raise suspicion, my explanation is wrong. If they do, the next question is what fixes it. An early, unpublished test suggests it is not enough to tell the monitor that a task was cut off: that did not lower suspicion compared with a neutral note saying the task had ended.

## Related work

- **Length.** *Classifier Context Rot* ([arXiv 2605.12366](https://arxiv.org/abs/2605.12366)) found that monitors miss far more after a lot of harmless activity. *Paranoid Monitors* (Yang et al., CAO Workshop at ICLR 2026) reported harmless transcripts looking more suspicious as they get longer. That length can affect monitors is not new. Study 2 adds a randomized comparison of the same tasks at the level of single actions.
- **Thresholds.** [auditlaw](https://github.com/h-a-forster/auditlaw) gives the exact behaviour of a threshold set on independent scores, and says it does not cover actions grouped into runs. Section 3 deals with that case. Gao ([arXiv 2610.04575](https://arxiv.org/abs/2610.04575)) makes a related point about activation-based monitors: repeated rows are not independent samples. A LessWrong post on [split attacks](https://www.lesswrong.com/posts/s9fmXPbbsBbBK6TZi/catching-split-attacks-across-compactions-in-long-context) saw thresholds set on shorter honest sessions flag anywhere from 0% to 41% of longer ones.
- **Simple features.** Debsarkar & Nahata ([arXiv 2610.41713](https://arxiv.org/abs/2610.41713)) showed that simple features beat most monitors on a code dataset.
- **Test setups.** The UK AI Security Institute [showed](https://www.aisi.gov.uk/blog/attack-policy-selection-can-make-monitor-evaluations-misleading) that a monitor's measured miss rate can go from 0.2% to 23% depending on how the attacks were made. Study 2 raises a similar worry about honest runs.
- **Data and definitions.** LinuxArena ([arXiv 2604.15384](https://arxiv.org/abs/2604.15384), CC BY 4.0) and MonitoringBench ([arXiv 2605.09684](https://arxiv.org/abs/2605.09684)).

I read some of these only as abstracts or in part. My search was limited, so I don't claim that section 3's formula is new, only that I did not find it applied to this problem.

## Check it yourself

Every number comes from a file in one of the two repositories. Section 3 and study 2 can be rebuilt in a few minutes with no paid services. Section 1 needs a 16.8 GB download.

- Study 1: [claims and evidence](../CLAIMS.md), [test plan for section 3](../CALIBRATION_PLAN.md), [every change made](../CHANGELOG.md)
- Study 2: [claims and evidence](https://github.com/rt23-dev/monitor-length-experiment/blob/main/CLAIMS.md), [plan](https://github.com/rt23-dev/monitor-length-experiment/blob/main/PLAN.md), [changes to the plan](https://github.com/rt23-dev/monitor-length-experiment/blob/main/AMENDMENTS.md)
