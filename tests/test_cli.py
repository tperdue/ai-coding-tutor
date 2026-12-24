import io
import json
import os
import tempfile
import unittest
from contextlib import chdir, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import httpx
from openai import OpenAI

from coding_tutor import cli


def reply(text, grounded=False):
    output = []
    citations = []
    if grounded:
        output.append({"type": "file_search_call", "id": "search_1", "status": "completed",
                       "queries": ["generators"]})
        citations.append({"type": "file_citation", "index": 0, "filename": "notes.md",
                          "file_id": "file_1"})
    output.append({"type": "message", "role": "assistant", "id": "msg_1", "status": "completed",
                   "content": [{"type": "output_text", "text": text, "annotations": citations}]})
    return {"id": "resp_1", "object": "response", "status": "completed", "output": output}


class TutorCLI(unittest.TestCase):
    def test_project_key_from_unrelated_working_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            project_env = Path(folder) / ".env"
            elsewhere = Path(folder) / "other-project"
            elsewhere.mkdir()
            (elsewhere / ".env").write_text("OPENAI_API_KEY=unrelated", encoding="utf-8")
            project_env.write_text('OPENAI_API_KEY="project-test-key" # comment', encoding="utf-8-sig")
            with (
                chdir(elsewhere),
                patch.object(cli, "PROJECT_ENV", project_env),
                patch.dict(os.environ, {"OPENAI_API_KEY": ""}),
            ):
                self.assertEqual(cli.api_key(), "project-test-key")
                with patch.dict(os.environ, {"OPENAI_API_KEY": "shell-test-key"}):
                    self.assertEqual(cli.api_key(), "shell-test-key")
                project_env.write_text("OPENAI_API_KEY=", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Set OPENAI_API_KEY"):
                    cli.api_key()
                project_env.unlink()
                with self.assertRaisesRegex(ValueError, "Set OPENAI_API_KEY"):
                    cli.api_key()

    def invoke(self, args, handler, *, default_store=""):
        client = OpenAI(api_key="test", base_url="https://tutor.invalid/v1", max_retries=0,
                        http_client=httpx.Client(transport=httpx.MockTransport(handler)))
        out, err = io.StringIO(), io.StringIO()
        with (
            patch.dict(os.environ, {"OPENAI_API_KEY": "test", "CODING_TUTOR_STORE": default_store}),
            patch.object(cli, "OpenAI", return_value=client),
            redirect_stdout(out), redirect_stderr(err)
        ):
            code = cli.main([str(arg) for arg in args])
        return code, out.getvalue(), err.getvalue()

    def test_learning_workflow(self):
        requests = []

        def respond(request):
            self.assertEqual(request.url.path, "/v1/responses")
            payload = json.loads(request.content)
            requests.append(payload)
            return httpx.Response(200, json=reply("Practice yielding values.", "tools" in payload))

        with tempfile.TemporaryDirectory() as folder:
            challenge = Path(folder) / "exercise.md"
            solution = Path(folder) / "answer.py"
            solution.write_text("yield 42", encoding="utf-8")
            for args in [
                ["path", "Build a data pipeline"],
                ["lesson", "Iterators", "--level", "beginner"],
                ["exercise", "Generators", "-o", challenge, "--store", "vs_1"],
                ["grade", challenge, solution],
            ]:
                code, _, err = self.invoke(args, respond)
                self.assertEqual(code, 0, err)
            graded = json.loads(requests[-1]["input"][0]["content"])
            self.assertEqual(graded["submission"][0]["text"], "yield 42")
            self.assertIn("Practice yielding values.", graded["challenge"]["text"])
            self.assertIn("notes.md (file_1)", challenge.read_text(encoding="utf-8"))
            self.assertEqual(requests[2]["tools"][0]["vector_store_ids"], ["vs_1"])
            self.assertEqual(requests[2]["tool_choice"], "required")
            self.assertNotIn("tools", requests[1])
            code, _, _ = self.invoke(["lesson", "Topic", "-o", challenge], respond)
            self.assertEqual(code, 1)
            self.assertEqual(len(requests), 4)

    def test_repeated_stores_override_default_across_tutoring_commands(self):
        requests = []

        def respond(request):
            payload = json.loads(request.content)
            self.assertEqual(payload["tool_choice"], "required")
            self.assertEqual(payload["tools"], [
                {"type": "file_search", "vector_store_ids": ["vs_python", "vs_api"]},
            ])
            requests.append(payload)
            return httpx.Response(200, json=reply("Use a generator.", grounded=True))

        flags = ["--store", "vs_python", "--store", "vs_api", "--store", "vs_python"]
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            Path("task.md").write_text("Write a generator.", encoding="utf-8")
            Path("answer.py").write_text("def gen(): yield 1", encoding="utf-8")
            for args in (["path", "APIs"], ["lesson", "APIs"], ["exercise", "APIs"],
                         ["grade", "task.md", "answer.py"], ["chat"]):
                with self.subTest(command=args[0]), patch("builtins.input", side_effect=[
                    "How?", "Why?", "/exit",
                ]):
                    code, out, err = self.invoke(args + flags, respond, default_store="vs_default")
                    self.assertEqual(code, 0, err)
                    self.assertIn("notes.md (file_1)", out)
        self.assertEqual(len(requests), 6)

    def test_default_store_without_flags(self):
        def respond(request):
            payload = json.loads(request.content)
            self.assertEqual(payload["tools"][0]["vector_store_ids"], ["vs_default"])
            return httpx.Response(200, json=reply("Use a generator.", grounded=True))

        code, _, err = self.invoke(["lesson", "Generators"], respond, default_store="vs_default")
        self.assertEqual(code, 0, err)

    def test_chat_followup_includes_prior_reply(self):
        turns = []

        def respond(request):
            turns.append(json.loads(request.content)["input"])
            return httpx.Response(200, json=reply("Try yield."))

        with patch("builtins.input", side_effect=["What is a generator?", "Why?", "/exit"]):
            code, _, err = self.invoke(["chat"], respond)
        self.assertEqual(code, 0, err)
        self.assertEqual(turns[1][1], {"role": "assistant", "content": "Try yield."})

    def test_store_upload_patterns(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            Path("folder.pdf").mkdir()
            Path("Course Notes").mkdir()
            for name in ("b.pdf", "a.pdf", "notes.md", "Course Notes/c.pdf", "guide[1].md"):
                Path(name).touch()

            self.assertEqual(cli.upload_paths(["*.pdf"]), [Path("a.pdf"), Path("b.pdf")])
            self.assertEqual(cli.upload_paths(["**/*.pdf"]), [
                Path("a.pdf"), Path("b.pdf"), Path("Course Notes/c.pdf"),
            ])
            self.assertEqual(cli.upload_paths(["b.pdf", "*.pdf", str(Path.cwd() / "*.pdf"),
                                               "Course Notes/?.pdf", "guide[1].md"]), [
                Path("b.pdf"), Path("a.pdf"), Path("Course Notes/c.pdf"), Path("guide[1].md"),
            ])

    def test_store_upload_validates_patterns_before_sending_files(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            Path("notes.md").touch()
            Path("folder.pdf").mkdir()
            code, out, err = self.invoke(["store", "upload", "vs_1", "*.md", "*.pdf"],
                                         lambda request: self.fail("Unexpected upload"))
            self.assertEqual(code, 1)
            self.assertEqual(out, "")
            self.assertIn("No files matched pattern: *.pdf", err)

    def test_store_upload_polls_and_reports_indexing_failure(self):
        for status in ("completed", "failed"):
            routes = []

            def respond(request):
                routes.append((request.method, request.url.path))
                if request.url.path == "/v1/files":
                    self.assertIn(b"sample notes", request.content)
                    return httpx.Response(200, json={"id": "file_1", "object": "file"})
                if request.method == "POST":
                    self.assertEqual(json.loads(request.content)["file_id"], "file_1")
                return httpx.Response(200, json={
                    "id": "file_1", "object": "vector_store.file", "status": status,
                    "last_error": {"code": "invalid_file", "message": "unreadable"}
                    if status == "failed" else None,
                })

            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "notes.md"
                path.write_text("sample notes", encoding="utf-8")
                code, out, err = self.invoke(["store", "upload", "vs_1", Path(folder) / "*.md", path],
                                             respond)
            self.assertEqual(routes, [("POST", "/v1/files"), ("POST", "/v1/vector_stores/vs_1/files"),
                                      ("GET", "/v1/vector_stores/vs_1/files/file_1")])
            self.assertEqual(code, int(status == "failed"), err)
            if status == "failed":
                self.assertIn("unreadable", err)
            else:
                self.assertIn("completed", out)

    def test_store_create_and_list(self):
        store = {"id": "vs_1", "name": "Books", "object": "vector_store"}

        def respond(request):
            self.assertEqual(request.url.path, "/v1/vector_stores")
            if request.method == "POST":
                self.assertEqual(json.loads(request.content), {"name": "Books"})
                return httpx.Response(200, json=store)
            return httpx.Response(200, json={"object": "list", "data": [store], "has_more": False})

        self.assertEqual(self.invoke(["store", "create", "Books"], respond)[:2], (0, "vs_1\n"))
        self.assertEqual(self.invoke(["store", "list"], respond)[:2], (0, "vs_1\tBooks\n"))
