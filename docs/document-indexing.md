# Uploading documents and confirming indexing

A successful upload for the tutor has two parts. OpenAI receives a file and indexes it in the selected vector store for search. The tutor waits for the indexing result for each document before advancing to the next. A `completed` result tells you the file is ready to search. Whether it answers a particular question depends on its contents.

## Make a small, verifiable first upload

In a practice folder, create `shelf-drill.md` with the following contents. The distinctive labels and expected order give you something specific to check later.

```text
Shelf drill
Process titles in arrival order: Moss, Fern, Moss.
Report each title once, in first-seen order, with its total.
Expected output: Moss 2, Fern 1. Empty input produces no rows.
```

Use the ID of your course store in `$library`. If you need to recover it, run `coding-tutor store list` and assign the desired ID to that variable.

```powershell
coding-tutor store upload $library shelf-drill.md
coding-tutor store files $library
```

The upload result includes the file ID, local filename, and status. The listing gives file IDs and statuses. Match the ID from the upload to the one in the listing. Filenames alone are ambiguous if two uploads have the same name. Keeping the upload output alongside your course notes makes later checks easier.

## Work through a partial batch

You can supply several paths in one invocation. The CLI first checks that every named path is a file. Once that check passes, it opens and uploads the files one by one. A later indexing or read failure can occur after an earlier file completed.

```powershell
coding-tutor store upload $library "Lab Notes.pdf" "API Examples.md"
```

If the second file fails, inspect the error and run `store files`. Preserve the first completed file’s ID. Correct the second document or its path and retry that file alone. Submitting the entire batch again can create duplicate entries. If you edit a local document after uploading, the remote copy does not track those edits. Distinctive filenames for revised editions help you identify which version a later answer cited. [Upload command reference](USER_GUIDE.md#store-upload) · [Checking citations](grounding-and-citations.md)
