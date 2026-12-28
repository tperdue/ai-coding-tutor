# Diagnosing a failed tutor workflow

Start with the first step that failed. A missing executable, an unreadable submission, an API error, and a lesson with weak citations each call for a different check. Repeating the whole workflow can create another store or upload another copy of a document.

## Identify where the failure happened

| Observation | Smallest useful check | Next action |
| --- | --- | --- |
| PowerShell cannot resolve the command | Run `Get-Command coding-tutor`. | Check the uv installation and tool directory on PATH. After moving the checkout, refresh the editable install from the new location. |
| Help works but the tutor asks for a key | The error names the project file. Check whether your shell overrides it with `[bool]$env:OPENAI_API_KEY`. | Update the intended credential source. Try one small lesson before starting a batch. |
| A challenge, submission, or context path fails | Inspect `Get-Location` and run `Test-Path -LiteralPath 'my file.md' -PathType Leaf`. | Quote the path and supply an existing UTF-8 text file. Use a vector store for a PDF reference. |
| The API returns an HTTP error | Read the reported HTTP status, error code, and parameter when available. | Confirm the credential and requested resource belong to the intended API project. For a model-specific failure, select a model available to that project. |
| HTTP 400 with `integer_above_max_value` and three or more stores | Earlier versions passed all IDs to one hosted search, which can exceed its store limit. | The updated CLI [searches each store separately](vector-stores.md#search-multiple-libraries). If the error persists, check which parameter the API rejected. |
| A file indexed, but the lesson lacks evidence | Inspect the Sources section and compare its file IDs to the upload results. | Verify the selected store contains the right edition and ask about an example actually present in it. |
| Generation stops at the output file | Check whether the output already exists and whether the parent folder is writable. | Choose a fresh filename in an existing folder before retrying. |

## Example diagnosis of a missing course reference

Suppose a lesson about the shelf drill describes generic dictionary counting and reports no file citations. First recover the correct library and inspect it. Assign its ID to `$library` before the second command.

```powershell
coding-tutor store list
coding-tutor store files $library
```

Match the intended file ID to a completed entry. If the file is already there, try a narrower question that names the exercise and pass the store explicitly. Use a fresh output filename for the diagnostic request.

```powershell
coding-tutor lesson "From the shelf drill in the course notes, explain its empty-input rule and cite the source." --store $library -o shelf-rule.md
```

If the new lesson cites the expected file, compare its claim to the original wording. If no completed entry matches, check your original upload result before submitting the missing document. [Troubleshooting reference](USER_GUIDE.md#troubleshooting-and-automation) · [How to check citations](grounding-and-citations.md)
