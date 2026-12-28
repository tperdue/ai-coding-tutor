# Coding Tutor

`coding-tutor` creates lessons, writes coding challenges, grades submitted source files, and suggests a sequence of projects toward a learning goal. Use `chat` for follow-up questions and `--store` to ground a session in your own books or API documentation.

See the [full user guide](docs/USER_GUIDE.md) for every command, its arguments, and worked PowerShell examples.

## Set up

Install once from this directory with Python 3.12+ and uv. The executable is available anywhere on your user PATH.

```powershell
uv tool install --editable .
coding-tutor --help
```

Save your key in the `.env` file beside this project's `pyproject.toml`. The editable installation reads that file from any working directory. Changes take effect on the next invocation. An existing `OPENAI_API_KEY` in your shell takes precedence. [OpenAI API key setup](https://developers.openai.com/api/docs/quickstart)

```dotenv
OPENAI_API_KEY=your-key-here
```

## Work through a project

```powershell
coding-tutor path "Build a Python log analyzer in four weekends" --level beginner -o path.md
coding-tutor lesson "Week one, reading logs line by line" --context path.md -o lesson.md
coding-tutor exercise "Parse one log entry" --context lesson.md -o challenge.md
# Write your implementation in parser.py, then submit it for review.
coding-tutor grade challenge.md parser.py -o feedback.md
coding-tutor chat --context challenge.md --context feedback.md
```

`grade` accepts multiple source files. It reviews the code against the challenge rubric, awards points, and suggests a revision and a test case. Grading uses static inspection. In `chat`, follow-up questions include the earlier turns from that session. Type `/exit` to finish.

Output goes to the terminal by default. `-o` writes a new Markdown file. `--context` accepts UTF-8 text files and can be repeated. Context and grading files are sent to OpenAI with your request.

## Save command arguments in TOML

Copy [lesson.example.toml](lesson.example.toml) to `lesson.toml` and replace the example IDs with IDs from `coding-tutor store list`. Each entry in `stores` corresponds to one `--store` flag. Omit the line to use your usual store setting.

```toml
command = "lesson"
topic = "Build a Python API that validates incoming requests"
level = "beginner"
stores = ["vs_python", "vs_fastapi"]
```

```powershell
coding-tutor --config-file lesson.toml
coding-tutor lesson --config-file lesson.toml --level intermediate
```

The CLI reads a TOML file only when you pass `--config-file`. Command-line arguments take priority over the file. See [configuration files](docs/USER_GUIDE.md#configuration-files) for reusable settings, relative paths, and other commands.

## Use your own reference library

```powershell
$library = coding-tutor store create "Python reference shelf"
coding-tutor store upload $library .\python-guide.pdf .\api-notes.md
coding-tutor store files $library
coding-tutor lesson "Iterators and generators" --store $library
```

To upload all PDFs in the current directory, run `coding-tutor store upload $library "*.pdf"`. Use `"**/*.pdf"` to include subdirectories. You can mix patterns and individual paths in one command.

Use `store list` to recover an existing store ID. Uploads wait for indexing and print a result per document. If an upload stops partway through a batch, the earlier completed files are already in the store. Use `store files` to inspect their status. OpenAI hosts the documents and vector store in your API project. [File search and supported formats](https://developers.openai.com/api/docs/guides/tools-file-search)

Repeat `--store` on any tutoring command to search multiple libraries together. Replace the example IDs with IDs from `coding-tutor store list`.

```powershell
coding-tutor path "Build a Python web service" --store vs_python --store vs_fastapi
coding-tutor lesson "Validate request bodies" --store vs_python --store vs_fastapi
```

With one or two stores, the tutor uses hosted file search. With three or more, it [searches each store separately](docs/vector-stores.md#search-multiple-libraries) and combines excerpts in one generation request. This applies to both TOML and repeated `--store` flags.

The tutor displays cited filenames and file IDs and flags answers without file citations. To set a single default library for the shell session, use `$env:CODING_TUTOR_STORE = $library`. Explicit `--store` flags override that default.

The default model is `gpt-5.4-mini`. Use `--model` for one command or set `CODING_TUTOR_MODEL` in your environment. For grounded requests, choose a model that supports Responses API file search. [Model capabilities](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

## Development

Run the offline SDK integration tests with `uv run python -m unittest discover -s tests -v`. The editable install picks up source changes automatically. After changing dependencies or moving the project, run `uv tool install --reinstall --editable .` from the project root.

The OpenAI API docs MCP connection supplied the implementation references for [Responses file search, p. 8](https://docsearch.studio/documents/d892cdc4-5012-4fe1-b322-1201fe36537f/versions/ee98a8a8-037e-4290-8a59-7fb74aa25208/source?page=8), [file indexing, p. 18](https://docsearch.studio/documents/28394088-53bf-4148-ac7c-1c302fb0d71d/versions/8c42ea43-fd6c-467f-8726-20069da063d8/source?page=18), and [CLI subcommand and help design, p. 13](https://docsearch.studio/documents/a2da2dd3-20ee-4330-a65e-117c0cafe8b0/versions/bb7bc721-1a29-4615-83f8-d5240c8a4c51/source?page=13).
