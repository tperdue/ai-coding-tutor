# Coding Tutor user guide

Coding Tutor turns a programming goal into projects, lessons, and exercises. You can give it your solution for a rubric-based review, discuss the feedback in a conversation, or ask it to teach from books and API documentation you upload. You run `coding-tutor` locally. The OpenAI API generates the teaching material and hosts any reference libraries you create.

## Find a command

| I want to… | Command | What I get |
| --- | --- | --- |
| Plan several weeks of learning around a project | [path](#path) | A sequence of builds with milestones and a capstone |
| Study one topic in a single session | [lesson](#lesson) | A timed lesson with a worked example and practice |
| Try a problem on my own | [exercise](#exercise) | A challenge brief, acceptance checks, and a rubric |
| Find out how my implementation measures up | [grade](#grade) | A scored review with evidence and a suggested revision |
| Ask questions and get hints as I work | [chat](#chat) | An interactive conversation |
| Create a reference library | [store create](#store-create) | A vector store ID |
| Find an existing library | [store list](#store-list) | Available store IDs and names |
| Add books or notes to a library | [store upload](#store-upload) | An indexed file ID for each successful upload |
| Check which files finished indexing | [store files](#store-files) | File IDs and indexing statuses |

For first-time use, start with [Setup and first lesson](#setup-and-first-lesson). For a command you already know, see [Shared tutoring arguments](#shared-tutoring-arguments) or jump to its entry above.

## Setup and first lesson

For the distinction between the installation folder and a course folder, including how the CLI locates the API key, see [Installation and configuration](installation-and-configuration.md).

From any folder on the installed host, use PowerShell to view the command list and generate your first lesson.

```powershell
coding-tutor --help
coding-tutor lesson "Teach me to count repeated values with a Python dictionary in 15 minutes" --level beginner
```

The first command shows local help. The second calls OpenAI and prints the lesson to your terminal. To keep it, add `-o first-lesson.md` to the lesson command. The file is created in your current folder.

**Installing on a new machine.** With uv and Python 3.12 or later available, open PowerShell in the project folder containing `pyproject.toml` and run `uv tool install --editable .`. The installed command uses this checkout. If you move the checkout, run `uv tool install --reinstall --editable .` from its new location.

**Setting the key.** Save `OPENAI_API_KEY=your-key-here` in the project’s `.env`, replacing the placeholder with your OpenAI API key. The CLI reads this file on each invocation, including when you run it elsewhere. A nonempty `OPENAI_API_KEY` in the current shell takes precedence. Help works without a key.

**Working with paths.** The project’s `.env` is resolved relative to the installed source. Input and output paths you pass on the command line are resolved relative to your current directory. Quote topics and paths containing spaces, such as `"Python dictionaries"` and `".\Course Notes\week one.md"`. Create the parent directory before saving output there.

## Configuration files

Use `--config-file FILE` to supply command arguments from a UTF-8 TOML file. The CLI reads only the file you explicitly select for this invocation. You can place the flag before or after the command. Keep the API key in `OPENAI_API_KEY` or the project's `.env`.

To save an entire command, copy [lesson.example.toml](../lesson.example.toml) to `lesson.toml`, replace the example store IDs, and run `coding-tutor --config-file lesson.toml`. To reuse settings across commands, leave out `command` and supply it on the command line. For example, save the following as `course.toml` with your own IDs.

```toml
level = "beginner"
stores = ["vs_python", "vs_fastapi"]
```

```powershell
coding-tutor path "Build a reporting API" --config-file course.toml -o path.md
coding-tutor lesson "Validate input" --config-file course.toml --context path.md
coding-tutor chat --config-file course.toml --store vs_python
```

The first two commands use both stores. The chat uses only `vs_python`. Command-line values override file settings, and each group of repeated `--store` or `--context` flags replaces its entire configured list. A command named in both places must match.

All five tutoring commands accept `level`, `model`, `stores`, and `context`. The following table gives the remaining keys. Supply required arguments in the file or on the command line.

| `command` | Required keys | Optional keys |
| --- | --- | --- |
| `"path"`, `"lesson"`, `"exercise"` | `topic` | `output` |
| `"grade"` | `challenge`, `submission` | `output` |
| `"chat"` | None | Shared settings only |
| `"store create"` | `name` | None |
| `"store list"` | None | None |
| `"store files"` | `id` | None |
| `"store upload"` | `id`, `files` | None |

Use strings for individual values. The keys `stores`, `context`, `submission`, and `files` also accept nonempty arrays of strings. You can use `store` as an alias for `stores`. Pick one spelling per file. For example, `files = ["*.pdf", "notes/*.md"]` supplies two upload patterns. If the file supplies only the challenge or destination ID, pass the remaining submission or upload paths on the command line.

Relative paths in TOML start in the configuration file's folder. Paths typed on the command line start in your working directory. For Windows paths, use forward slashes or TOML single quotes, such as `context = ['C:\Courses\week one.md']`. Check any supplied configuration before running it, since it can select local files to send to OpenAI.

## Shared tutoring arguments

To decide what to put in the topic, a learner profile, or an attached file, see [Giving the tutor the right context](learner-context.md).

The five tutoring commands are `path`, `lesson`, `exercise`, `grade`, and `chat`. Put their options **after** the command name. In the syntax lines below, uppercase words stand for values you supply, brackets indicate optional arguments, and `...` indicates repetition. Omit the brackets and ellipses when typing commands.

| Argument | Available on | What it does and when to use it |
| --- | --- | --- |
| `--level TEXT` | All five | Describes your experience in free text. Use `--level "Comfortable with loops, new to dictionaries"` to tell the tutor what it can assume. Optional, with no preset level. |
| `--context FILE` | All five | Sends the complete contents of a local UTF-8 text file as background. Use `--context plan.md` to align a lesson with a plan. Repeat the flag for each file, e.g. `--context challenge.md --context feedback.md`. Both files accompany the request. |
| `--config-file FILE` | All commands | Use an explicitly selected [TOML file](#configuration-files) for this invocation. |
| `--store ID` | All five | Repeat to search multiple libraries together, as in `--store $books --store $apiDocs`. Use IDs from `store create` or `store list`. The CLI sends each ID once. |
| `--model MODEL` | All five | Chooses the OpenAI model for this command. For example, use `--model gpt-5.4-mini` to select that model even when your shell has a different default. Choose a model available to your API project that supports Responses and, when using a store, file search. |
| `-o FILE`, `--output FILE` | path, lesson, exercise, grade | Saves the Markdown response as a **new** UTF-8 file. For example, `-o draft.md` and `--output draft.md` have the same effect. Omit the option to print the response. An existing output filename causes an error. |
| `-h`, `--help` | Every command and subcommand | Prints the help for that level and exits. Try `coding-tutor -h` for the top level, `coding-tutor grade --help` for grading, or `coding-tutor store upload -h` for upload arguments. |

**Choosing context or a store.** For feedback on the exact code you just wrote, pass the code as a submission to `grade`. For a few pages of personal notes to include in full, use `--context`. For a book or a library you’ll reuse across requests, upload it once and use `--store`. You can combine context and a store, for example to tailor a lesson to your saved learning path while drawing technical details from a reference book.

**Choosing defaults.** For the model and stores, the CLI checks command-line flags first, then the selected TOML file, then `CODING_TUTOR_MODEL` and `CODING_TUTOR_STORE` in the environment. The built-in model is `gpt-5.4-mini`. Without a store selection, the tutor generates a response without searching a library. The project’s `.env` loader reads only `OPENAI_API_KEY`. PowerShell environment variables keep these defaults in effect for the current session.

```powershell
$env:CODING_TUTOR_MODEL = "gpt-5.4-mini"
# After assigning a store ID to $library:
$env:CODING_TUTOR_STORE = $library
# Clear the library default when you finish using it:
Remove-Item Env:CODING_TUTOR_STORE -ErrorAction SilentlyContinue
```

## Path

Work through a three-weekend project, define readiness checks, and revise the plan after a milestone in [Project-based learning paths](learning-paths.md).

```text
coding-tutor path TOPIC [--level TEXT] [--context FILE]... [--store ID]... [--model MODEL] [-o FILE]
```

Use `path` when you know what you want to build but need help deciding what to learn first. The required **TOPIC** describes your end goal. Include your language, time budget, and constraints in the same quoted argument. The tutor proposes projects in prerequisite order, with deliverables, time estimates, readiness checks, a capstone, and a first coding session.

```powershell
coding-tutor path "Build a library checkout report in Python over four weekends" --level "I can write loops and functions" -o path.md
```

To revise the path around a course syllabus and an indexed textbook, supply both sources. Here and in later examples, `$library` holds a store ID, and any named input file must already exist.

```powershell
coding-tutor path "Adapt the checkout project to three weekends" --context path.md --context syllabus.md --store $library --model gpt-5.4-mini --output revised-path.md
```

## Lesson

For a worked example of turning one skill into a timed session and narrowing an overambitious lesson, see [Lesson planning](lesson-planning.md).

```text
coding-tutor lesson TOPIC [--level TEXT] [--context FILE]... [--store ID]... [--model MODEL] [-o FILE]
```

Use `lesson` to study one topic. The required **TOPIC** can name a concept, a task, or a milestone in a saved path. Ask for the session length in the topic. The lesson covers objectives, prerequisites, a timed sequence, a worked example, guided and independent practice, and a check for understanding.

```powershell
coding-tutor lesson "Week one of my path: count checkouts per book in 20 minutes" --level beginner --context path.md -o lesson.md
```

For a lesson based on a book, select its library and ask for a specific exercise and its sample data.

```powershell
coding-tutor lesson "Teach the dictionary exercise in the reference notes. Include its sample data and cite the source." --store $library --model gpt-5.4-mini --output book-lesson.md
```

## Exercise

Learn to turn a skill into an implementable contract with edge cases and a rubric in [Focused coding exercises](coding-exercises.md).

```text
coding-tutor exercise TOPIC [--level TEXT] [--context FILE]... [--store ID]... [--model MODEL] [-o FILE]
```

Use `exercise` when you want a problem to solve yourself. The required **TOPIC** specifies the skill to practice. Include constraints such as “standard library only” or “finish in 15 minutes.” The tutor is asked to produce one deliverable, sample inputs and outputs, edge cases, acceptance checks, an optional hint, and a 100-point rubric. Save the brief so `grade` can review your solution against the same requirements.

```powershell
coding-tutor exercise "Count checkouts per book in Python. Include a test case with repeated titles." --level beginner --context lesson.md -o challenge.md
```

For practice tied to reference material, keep the lesson as context and add the library. Saving the second brief to a fresh filename lets you compare both challenges.

```powershell
coding-tutor exercise "Write a second challenge based on the indexed notes about dictionaries" --context lesson.md --store $library --model gpt-5.4-mini --output challenge-2.md
```

## Grade

For choosing evidence, investigating a deduction, and comparing attempts, see [Grading and revision](grading-and-revision.md).

```text
coding-tutor grade CHALLENGE SUBMISSION [SUBMISSION ...] [--level TEXT] [--context FILE]... [--store ID]... [--model MODEL] [-o FILE]
```

| Required argument | What to pass | Example use |
| --- | --- | --- |
| `CHALLENGE` | One UTF-8 file containing the problem statement and any rubric. Put it first. A hand-written challenge works too. | `challenge.md` identifies the requirements and point scale. |
| `SUBMISSION` | One or more UTF-8 source files after the challenge. Name each file separately. | `checkout.py test_checkout.py` submits the implementation and its tests for review together. |

Once you have written `checkout.py`, you can save its first review alongside the challenge.

```powershell
coding-tutor grade challenge.md checkout.py -o feedback.md
```

After revising the implementation and writing tests, ask for feedback on both files. The earlier review supplies background. The challenge provides the grading criteria for both attempts.

```powershell
coding-tutor grade challenge.md checkout.py test_checkout.py --level "First Python project" --context feedback.md --store $library --model gpt-5.4-mini --output second-review.md
```

Grading is a **static review**. The tutor reads the submitted code, assigns points by criterion, cites evidence by filename, and suggests a test and a revision. Run your own test suite to verify runtime behavior. If the challenge contains a rubric, the tutor is instructed to use its point scale. If it has none, the tutor is instructed to explain the criteria and allocate 100 points.

## Chat

For a hint-by-hint conversation and a way to carry progress to the next session, see [Tutoring conversations](tutoring-conversations.md).

```text
coding-tutor chat [--level TEXT] [--context FILE]... [--store ID]... [--model MODEL]
```

Use `chat` to ask follow-up questions or request hints. It takes no positional arguments. Start it with `coding-tutor chat` and type your first question at the `You>` prompt. Load the challenge and feedback at startup to discuss your earlier work.

```powershell
coding-tutor chat --level beginner --context challenge.md --context feedback.md --store $library --model gpt-5.4-mini
```

The following three questions build on one another. Enter each at the tutor prompt.

```text
You> Which rubric criterion should I work on first?
You> Give me a hint for that criterion without writing the solution.
You> What small input would reveal whether my revision works?
You> /exit
```

Within a session, each question includes the previous conversation, so “that criterion” can refer to the previous answer. A store selected at startup is searched on each turn. Type `/exit` to leave. End-of-input also closes the session. Chat displays replies in the terminal and keeps its history in memory for the session. For a record you can reuse later, save relevant text yourself and pass it to the next session with `--context`.

## Store

Decide which course materials belong together and how to select a library across sessions in [Organizing vector stores](vector-stores.md).

A vector store is a named, hosted library of documents that the tutor can search. Choose one of four actions after `coding-tutor store` (`create`, `list`, `upload`, or `files`). Run `coding-tutor store --help` to see the choices. In PowerShell, the following four steps take you from an empty library to a lesson with checkable sources.

### Store create

```text
coding-tutor store create NAME
```

**NAME** is the required display name for a new library. Quote a multiword name. The command prints the new store ID to standard output, so you can capture it directly. Each successful invocation creates a new store.

```powershell
$library = coding-tutor store create "Library checkout course"
$library
```

### Store list

```text
coding-tutor store list
```

Use this command without arguments to recover a store ID, for example when you open a new PowerShell session. It prints one tab-separated row per available store, with the **ID first** and the **name second**. Copy the ID for the desired library into `$library` if you are reconnecting to an existing store.

```powershell
coding-tutor store list
```

### Store upload

For a sample document, an indexing check, and recovery from a partial batch, see [Document indexing](document-indexing.md).

```text
coding-tutor store upload ID FILE_OR_PATTERN [FILE_OR_PATTERN ...]
```

| Required argument | What to pass | Example use |
| --- | --- | --- |
| `ID` | The destination vector store ID. | `$library` selects the library you just created. |
| `FILE_OR_PATTERN` | One or more local paths or wildcard patterns. Quote patterns and paths that contain spaces. | `checkout-notes.md ".\Course Notes\*.pdf"` indexes a short exercise and all PDFs in Course Notes. |

For a first upload, create a short Markdown exercise in a practice folder where `checkout-notes.md` is a fresh filename.

```powershell
"Checkout drill: the log contains Fern, Moss, Fern. Count by title and report Fern 2, Moss 1 in first-seen order." | Set-Content -Encoding utf8 checkout-notes.md
coding-tutor store upload $library checkout-notes.md
```

To upload every PDF in the current working directory, run

```powershell
coding-tutor store upload $library "*.pdf"
```

Use `"**/*.pdf"` to include subdirectories. You can mix patterns and individual files in one command. For example, to upload the PDFs in Course Notes alongside a Markdown file, run

```powershell
coding-tutor store upload $library ".\Course Notes\*.pdf" api-notes.md
```

The CLI checks the entire batch before uploading. If a file is missing or a pattern matches no files, nothing is uploaded. Patterns skip directories. Overlapping paths and patterns upload each file once per command.

The CLI uploads and indexes files one at a time. It prints progress to standard error. Each successful file produces a tab-separated row on standard output containing its **file ID**, **filename**, and `completed`. Keep these IDs to match uploads with lesson citations. If indexing fails partway through a batch, earlier successes remain in the library. Inspect the statuses before retrying the remaining documents.

### Store files

To match an answer’s source to the exact uploaded file and check its claims, see [Grounding and citations](grounding-and-citations.md).

```text
coding-tutor store files ID
```

**ID** is the required store ID to inspect. The command prints each **file ID** and its **indexing status**. Look for `completed` next to the uploaded file’s ID. Use the **store ID** when asking the tutor to teach from that library.

```powershell
coding-tutor store files $library
coding-tutor lesson "Teach the checkout drill in the notes, including its exact input and expected output. Cite the source." --store $library -o cited-lesson.md
```

Open `cited-lesson.md`. Check that its worked example uses the names and counts from your notes and that its **Sources** section includes `checkout-notes.md` and the matching file ID. The CLI builds that section from file citations returned by OpenAI. If search completes without a file citation, the CLI says so at the start of the response.

## Troubleshooting and automation

Trace a failed request with [Diagnosing a tutor workflow](troubleshooting.md). For a PowerShell example that passes a saved lesson into an exercise and checks each result, see [Saving work and scripting the tutor](files-and-automation.md).

| Symptom | What to check |
| --- | --- |
| PowerShell cannot find `coding-tutor` | Run `Get-Command coding-tutor`. If you just installed the tool with uv, run `uv tool update-shell`, reopen PowerShell, and try `coding-tutor --help`. |
| The CLI asks for `OPENAI_API_KEY` or reports an authentication error | Check the key in the project-root `.env` and whether the current shell has an overriding value. To use the file for this shell, run `Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue` and retry. |
| A file cannot be found or decoded | Check the current folder with `Get-Location` and quote the full path if needed. Context, challenge, and submission files must be UTF-8 text. Upload a PDF with `store upload` and select its library with `--store`. |
| The CLI reports that an output file exists | Supply a fresh name such as `--output feedback-v2.md`. Make sure its parent folder exists. |
| A grounded reply has no citations | Run `store files` on the chosen store, verify the intended file completed indexing, and ask a question about a specific example or section you know it contains. |
| A script needs to detect failure | Check `$LASTEXITCODE` immediately after the command. Success returns `0`, handled API or file errors return `1`, argument errors return `2`, and a handled keyboard interrupt returns `130`. |

When scripting, capture standard output for generated text, IDs, or result rows. Diagnostics and upload progress go to standard error. With `-o`, the Markdown goes to the named file and the save confirmation goes to standard error.
