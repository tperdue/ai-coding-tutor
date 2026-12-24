# Designing a project-based learning path

A path answers “What should I build next, and how will I know I’m ready?” Use it for a goal that spans several sessions. Its milestones should produce things you can inspect, such as a function with passing tests, a report generated from a fixture, or a command someone else can use.

## Give the tutor enough information to size the work

Suppose your goal is a checkout report for a small library. “Learn Python” leaves the scope open. A useful request names the finished product, the skills you already have, and the time you can spend.

```powershell
coding-tutor path "Build a Python CLI that reads a checkout CSV and prints counts by title. I have three weekends, two hours each. Use only the standard library. Give each weekend a deliverable I can demonstrate." --level "I can write loops and functions. File handling and tests are new to me." -o checkout-path.md
```

Read the milestones in order. Could you start the first session with the skills you listed? Does each deliverable supply something the next one needs? For this project a plausible sequence is counting a list of titles, reading titles from a CSV, then exposing the report as a command. A readiness check for the first milestone could be predicting and verifying the counts for three titles, two of which match.

## Adapt the plan after doing some work

The path is an editable Markdown file. Mark what you completed and record what took longer than expected. For example, “I can count repeats. A blank CSV row still crashes my reader.” Save that observation in `progress.md` and supply it alongside the original path.

```powershell
coding-tutor path "Replan the remaining two weekends. Keep completed milestones and make blank-row handling the first task." --context checkout-path.md --context progress.md -o checkout-path-v2.md
coding-tutor lesson "Teach the first unfinished milestone in 25 minutes" --context checkout-path-v2.md -o next-lesson.md
```

Each invocation receives the files you explicitly select. Keeping both versions lets you see why the sequence changed. Use the latest one as context when planning the next session. [Path command reference](USER_GUIDE.md#path)
