# Planning a single lesson

A lesson turns one skill into a session you can actually finish. Give the tutor a starting point, an observable outcome, and a time budget. “Given a short log, predict the count after each row” is easier to teach and assess in 20 minutes than “understand dictionaries.”

## Ask for a lesson you can teach or follow

```powershell
coding-tutor lesson "In 20 minutes teach me to count book titles with a dictionary. Start with an empty dictionary and trace the count after each title. End with an unseen input I can predict." --level "I can trace a for loop" -o counting-lesson.md
```

Open the lesson and inspect three parts before starting.

| Part | How to use it |
| --- | --- |
| Prerequisites and objectives | Check that the first example uses constructs you recognize and that success can be demonstrated. |
| Worked example and guided practice | Trace one input on paper. Cover the tutor’s output, predict the next state, then compare. |
| Independent practice and comprehension check | Change the input or remove a hint. Explain why the new output follows from the code. |

For the sequence Fern, Moss, Fern, ask which iteration first needs an existing count. That question exposes the difference between initializing a key and updating it. Getting the final total right once may conceal a guess.

## Narrow a lesson that is too ambitious

If the lesson introduces dictionaries, CSV parsing, and command-line arguments at once, keep the useful exercise and ask for a shorter session. Mention the original file explicitly so the tutor can reuse its example.

```powershell
coding-tutor lesson "Keep the book-title example. Spend ten minutes on initializing and updating dictionary entries, with one prediction question. Save file reading for a later lesson." --context counting-lesson.md -o counting-mini-lesson.md
```

To teach from a particular book, add `--store` with its indexed store ID and identify the chapter or example in the topic. Check what the cited book actually says before attributing the tutor’s lesson sequence to it. [Lesson command reference](USER_GUIDE.md#lesson) · [Grounding and citations](grounding-and-citations.md)
