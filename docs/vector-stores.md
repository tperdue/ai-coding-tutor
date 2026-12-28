# Organizing reference material in vector stores

A vector store is a hosted library in your OpenAI API project. You can add reference files once, then select the same library for many lessons, challenges, grades, and conversations. Each successful creation returns an ID. The name helps a person recognize a store in a listing, while the ID selects the store in commands.

## Choose a useful boundary

Put documents together when a learner would reasonably want an answer drawn from any of them. A course syllabus, its lab notes, and a reference for the same API version can share a store. If two editions give different instructions for the same method, separate stores let you choose the edition explicitly.

```powershell
$library = coding-tutor store create "Python reporting course - winter edition"
if ($LASTEXITCODE -ne 0) { throw "Could not create the course library." }
coding-tutor store list
```

Capture the ID when creating the library. The listing prints the ID followed by the name on each row. When opening a new shell, run `store list` to find the existing library. Running `store create` again creates another store, even if you supply a familiar name. Upload documents to the selected store before using it for a grounded request.

## Search multiple libraries

Repeat `--store` for each library you want to search. For example, if `$library` holds your course store ID and `$apiDocs` holds your API reference store ID, run

```powershell
coding-tutor lesson "Use the reporting API for the first lab" --store $library --store $apiDocs
```

You can also list IDs in a [TOML configuration file](USER_GUIDE.md#configuration-files).

```toml
stores = ["vs_python", "vs_fastapi", "vs_postgresql"]
```

The CLI removes duplicate IDs. With one or two distinct IDs, it uses hosted file search. For three or more, it calls [vector store search](https://developers.openai.com/api/docs/guides/retrieval) once per store, then sends the combined excerpts in one generation request. Each chat turn repeats the searches. Extra searches and excerpt text can increase latency and input token usage.

For separate searches, the query uses up to the first 2,000 characters of the topic, grading challenge, or current chat question. The CLI divides the excerpt budget evenly across stores. If a search fails, the request stops. A successful answer may cite only some of the stores. Check the Sources section to see which files it cites.

## Keep course selection predictable

A shell default is convenient for a whole afternoon in one course. If you supply any `--store` flags, the CLI uses only the IDs you specify for that command.

```powershell
$env:CODING_TUTOR_STORE = $library
coding-tutor lesson "Teach the first exercise in the winter lab notes"
Remove-Item Env:CODING_TUTOR_STORE
```

The default applies across working directories in the same shell. Clearing it changes which library future requests search. Uploaded documents and the store remain in the OpenAI project. Record the store ID with your course notes if you regularly switch between similar names. [Store commands](USER_GUIDE.md#store) · [Uploading and indexing](document-indexing.md)
