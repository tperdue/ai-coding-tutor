# Writing a focused coding exercise

Use `exercise` when you want a brief you can implement and grade later. A useful brief defines the interface, examples, edge cases, and the evidence required for full credit. Narrowing the problem leaves room to reason about the difficult part.

## Design the contract before coding

```powershell
coding-tutor exercise "Design a 20-minute Python challenge for count_titles(titles). The input is a list of strings. Return counts in first-seen order. Include empty input and nonadjacent repeats, a 100-point rubric, and one hint." --level "Comfortable with loops" -o challenge.md
```

Read the generated brief as if you were writing tests for someone else’s implementation. Could two people agree on the right result? If the example uses `["Fern", "Moss", "Fern"]`, it should settle whether the second occurrence increments Fern and whether Fern stays first. If the order is part of the contract, a test can compare the ordered list of result items. Python dictionary equality alone would accept the same pairs in another order.

Look for ambiguity that matters to the learner. Does “same title” mean an exact match, or should capitalization be normalized? If the brief leaves this open, choose a rule and edit the saved challenge before attempting it. The saved text becomes the specification for grading.

## Change difficulty while keeping the skill in focus

For a first attempt, use a short in-memory list. A harder variant can introduce a one-pass input iterator while keeping counting and order as the central skills. Name both the requirement to retain and the new constraint.

```powershell
coding-tutor exercise "Make a second challenge with the same counting rules. This time the input can be consumed only once. Include a test idea that distinguishes one-pass implementations." --context challenge.md -o challenge-iterator.md
```

Write your implementation in a separate source file. When ready, submit the matching version of the brief. Grading a first attempt against the iterator variant would change the criteria after the fact. [Exercise command reference](USER_GUIDE.md#exercise) · [Grading and revision](grading-and-revision.md)
