# Checking what a grounded answer used

A grounded request asks the tutor to search a chosen library and use relevant passages as evidence. The CLI adds OpenAI file search to the Responses API request when a store is selected, requires a tool call, and checks that a file search completed. The model writes the teaching material. The CLI gathers file citation annotations from the response into a Sources section, with one entry per cited file ID.

## Check a lesson against a known source

Use a store containing the sample `shelf-drill.md` from the indexing guide. Ask for an identifiable exercise, leaving its data out of the prompt. This lets you compare the response with the document afterward.

```powershell
coding-tutor lesson "Teach the shelf drill from my notes. Give its exact input, expected output, and empty-input rule. Cite the exercise and add a new practice question." --store $library -o shelf-lesson.md
```

Open the lesson and check three things.

1. **Identity.** Match the filename and file ID under Sources to the upload result. Matching IDs distinguish different uploads with the same filename.
2. **Fidelity.** Compare the lesson with the document. For the sample drill, the order is Moss, Fern, Moss, and the report must show Moss 2 before Fern 1. Reversing those rows changes the requirement.
3. **Attribution.** The new practice question is the tutor’s contribution. Check that any rule attributed to the course material actually appears there. A file-level citation identifies a document and does not establish that every sentence came from it.

## Understand an empty Sources result

If the search completes with no file citations, the CLI prefixes the response with a notice. Check the selected store, look for the uploaded file’s `completed` status, and ask about a recognizable heading or example. If the material covers dictionary counting and the question asks about database indexes, add an appropriate reference or narrow the topic.

An incomplete search raises an error. Treat that outcome as a failed request. If search completed and returned a cited lesson, you can pass the lesson into `exercise` as context and select the same store again for fresh source grounding. A citation reproduced inside a context file is text, while a Sources section generated from the new response reflects that response’s file annotations. [Store files and cited lesson example](USER_GUIDE.md#store-files) · [Indexing sample](document-indexing.md)
