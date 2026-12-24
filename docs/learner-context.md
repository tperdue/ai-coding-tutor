# Giving the tutor the right context

The topic tells the tutor what to do. Learner level describes what it can assume. Context files supply evidence it needs to tailor the response. These inputs work together. A learner who knows SQL aggregation but is new to Python may benefit from a different explanation of dictionary counting than someone learning loops for the first time.

## Pick the input that matches the information

| What you want the tutor to know | Where it belongs | Example |
| --- | --- | --- |
| What success looks like today | Topic, or your question in chat | “Trace three checkouts and predict the final counts.” |
| What you can already do | `--level` | “I know SQL GROUP BY and can read a Python loop.” |
| What happened in your last session | A UTF-8 file passed with `--context` | A short note with a failing input, your prediction, and the observed result |
| What should earn points | The challenge and submitted source files passed to `grade` | The original rubric followed by the files for this attempt |
| Which book should inform a lesson | An indexed library selected with `--store` | A course reader you will use for several exercises |

## Make one note do useful work

Save three lines like these in a UTF-8 file named `progress.md`.

```text
I can count one book title with an integer.
For ["Fern", "Moss", "Fern"], my loop reports Fern only once.
I want to explain what the dictionary contains after each iteration.
```

```powershell
coding-tutor lesson "Use my failing input for a ten-minute tracing exercise" --level "I know loops" --context progress.md -o tracing.md
```

The CLI reads the complete file and sends its text and filename with the request. For two background files, repeat the flag, as in `--context progress.md --context syllabus.md`. Choose files that bear directly on the task. If you need a few lines from a large log, copy those lines into a short note first. For a PDF or a book-length reference, use the library workflow.

## Reuse context across commands

A saved response can become context for the next step. Each one-shot command starts a new request. Saving a lesson alone does not attach it to a later exercise. Select the lesson explicitly when you want that continuity.

```powershell
coding-tutor exercise "Give me an unseen input that tests the same skill" --context tracing.md --context progress.md -o tracing-challenge.md
```

Read the new brief for evidence of adaptation. Does it exercise the failure you described? If the exercise drifts into file parsing, tighten the topic to “in-memory lists only.” [Shared tutoring arguments](USER_GUIDE.md#shared-tutoring-arguments)
