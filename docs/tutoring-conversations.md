# Working through a problem in chat

A tutoring conversation is useful when your next question depends on the previous answer. At startup, give the tutor the evidence it should have for the whole discussion. A saved challenge and one attempt at solving it often provide enough context.

```powershell
coding-tutor chat --level "I can trace loops but struggle with repeated keys" --context challenge.md --context checkout.py
```

## Ask for the smallest hint that moves you forward

At the `You>` prompt, submit one question at a time. This example progresses from prediction to diagnosis and then to a test the learner can run.

```text
You> Give me a three-title input where replacing a count and incrementing it give different answers. Let me predict both.
You> I predict the last Fern leaves a count of 1 in my version. Which line in my file should I trace?
You> Give me one question to ask myself before editing that line.
You> /exit
```

The CLI sends earlier questions and answers with each subsequent question so references such as “that line” have meaning. Context files are read when chat starts. If you edit a local file midway, the running conversation still has the original contents. Start a fresh session with the updated file to review the revision. Selecting a vector store at startup requests a file search on each turn.

## Carry useful progress into a later session

Before leaving, ask the tutor to summarize the failing input, your hypothesis, and the next experiment. Copy the useful part into `session-notes.md`. `/exit` or end-of-input ends the conversation. The CLI keeps no local chat transcript for automatic resumption.

```powershell
coding-tutor chat --context session-notes.md --context checkout.py
```

Start the new conversation by saying what you tried and what happened. If the previous discussion was about the rubric, include the saved review too. This restores the specific evidence needed for the next question. [Chat command reference](USER_GUIDE.md#chat)
