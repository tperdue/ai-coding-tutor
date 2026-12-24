# Saving work and scripting the tutor

The tutor uses Markdown files as handoffs between one-shot commands. Without an output option, the response is printed to standard output. With `-o` or `--output`, the response is written as a new UTF-8 file and a save confirmation goes to standard error. This lets a script distinguish the generated artifact from progress messages.

## Build a two-step workflow

Run the following from a practice folder with fresh output names. After the first command succeeds, the second reads that exact file as background. Checking the exit code matters when a previous run has already left files in that directory.

```powershell
coding-tutor lesson "Teach counting repeated book titles using a dictionary" -o counting.md
if ($LASTEXITCODE -ne 0) { throw "Lesson generation failed." }

coding-tutor exercise "Give me one challenge based on the lesson" --context counting.md -o counting-practice.md
if ($LASTEXITCODE -ne 0) { throw "Exercise generation failed." }
```

Use a fresh filename such as `counting-v2.md` for a revision, or create a new folder for each run. Parent directories must exist. Output files are opened for exclusive creation. A failed invocation cannot be assumed to have produced a usable artifact merely because a file of that name exists.

## Capture the appropriate output

| Operation | Standard output on success | How a script can use it |
| --- | --- | --- |
| One-shot tutoring command without `-o` | Markdown response | Display it or capture the lines in a variable. |
| `store create` | Store ID | Assign it directly to `$library`. |
| `store list` or `store files` | Tab-separated rows | Split each row on a tab to obtain the ID and name or status. |
| `store upload` | One tab-separated row for each successful file | Record the ID and filename before starting a later batch. |

Keep standard error separate when capturing an ID. Upload progress and diagnostics use that stream. For a dependency chain, inspect `$LASTEXITCODE` immediately after each external command. The CLI returns `0` on success, `1` for handled request or file errors, `2` for argument errors, and `130` for a handled keyboard interrupt. Some store listings are legitimately empty, so the absence of rows alone cannot diagnose failure. [Troubleshooting and automation reference](USER_GUIDE.md#troubleshooting-and-automation)
