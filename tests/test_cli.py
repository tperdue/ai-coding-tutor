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

    def test_config_only_lesson_with_multiple_stores(self):
        def respond(request):
            payload = json.loads(request.content)
            self.assertEqual(payload["model"], "course-model")
            self.assertEqual(payload["tools"][0]["vector_store_ids"], ["vs_python", "vs_api"])
            prompt = json.loads(payload["input"][0]["content"])
            self.assertEqual(prompt["topic"], "API basics")
            self.assertEqual(prompt["experience"], "beginner")
            self.assertEqual([doc["text"] for doc in prompt["background_material"]], ["A", "B"])
            return httpx.Response(200, json=reply("Start here.", grounded=True))

        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            course = Path("Course Notes")
            course.mkdir()
            (course / "a.md").write_text("A", encoding="utf-8")
            (course / "b.md").write_text("B", encoding="utf-8")
            config = course / "lesson.toml"
            config.write_text("""
                command = "lesson"
                topic = "API basics"
                level = "beginner"
                model = "course-model"
                stores = ["vs_python", "vs_api", "vs_python"]
                context = ["a.md", "b.md"]
                output = "result.md"
            """, encoding="utf-8-sig")
            with patch.dict(os.environ, {"CODING_TUTOR_MODEL": "env-model"}):
                code, _, err = self.invoke(["--config-file", config], respond, default_store="vs_env")
            self.assertEqual(code, 0, err)
            self.assertIn("Start here.", (course / "result.md").read_text(encoding="utf-8"))

    def test_large_config_searches_each_store_and_generates_one_lesson(self):
        searches = []
        generations = []

        def respond(request):
            payload = json.loads(request.content)
            if request.url.path.endswith("/search"):
                store_id = request.url.path.split("/")[-2]
                searches.append(store_id)
                self.assertEqual(payload["query"], "API basics")
                return httpx.Response(200, json={
                    "object": "vector_store.search_results.page", "has_more": False,
                    "data": [{"file_id": f"file-{store_id}", "filename": f"{store_id}.md",
                              "score": 0.9, "attributes": None,
                              "content": [{"type": "text", "text": f"Excerpt from {store_id}"}]}],
                })
            self.assertEqual(request.url.path, "/v1/responses")
            generations.append(payload)
            self.assertNotIn("tools", payload)
            self.assertNotIn("tool_choice", payload)
            passages = json.loads(payload["input"][-2]["content"])["library_search_results"]
            self.assertEqual([p["text"] for p in passages],
                             ["Excerpt from vs_a", "Excerpt from vs_b", "Excerpt from vs_c"])
            self.assertEqual(json.loads(payload["input"][-1]["content"])["topic"], "API basics")
            return httpx.Response(200, json=reply("See [file-vs_c] and [file-vs_a]."))

        with tempfile.TemporaryDirectory() as folder:
            config = Path(folder) / "lesson.toml"
            config.write_text('command = "lesson"\ntopic = "API basics"\n'
                              'stores = ["vs_a", "vs_b", "vs_c", "vs_a"]', encoding="utf-8")
            code, out, err = self.invoke(["--config-file", config], respond)
        self.assertEqual(code, 0, err)
        self.assertEqual(searches, ["vs_a", "vs_b", "vs_c"])
        self.assertEqual(len(generations), 1)
        self.assertIn("vs_c.md (file-vs_c)", out)
        self.assertIn("vs_a.md (file-vs_a)", out)
        self.assertNotIn("vs_b.md", out)

    def test_large_store_list_stops_on_search_failure_and_reports_parameter(self):
        def respond(request):
            self.assertEqual(request.url.path, "/v1/vector_stores/vs_a/search")
            return httpx.Response(400, json={"error": {
                "message": "sensitive request text", "code": "integer_above_max_value",
                "param": "max_num_results", "type": "invalid_request_error",
            }})

        code, out, err = self.invoke(["path", "APIs", "--store", "vs_a", "--store", "vs_b",
                                      "--store", "vs_c"], respond)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("parameter max_num_results", err)
        self.assertNotIn("sensitive request text", err)

    def test_config_is_explicit_and_cli_replaces_configured_lists(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            Path("config.toml").write_text("""
                topic = "old"
                model = "old"
                level = "advanced"
                store = ["vs_a", "vs_b"]
                context = "old.md"
            """, encoding="utf-8")
            args = cli.parse_args(["lesson", "plain"])
            self.assertIsNone(args.store_ids)
            self.assertIsNone(args.level)
            args = cli.parse_args(["path", "new", "--config-file", "config.toml", "--model", "new",
                                   "--store", "vs_c", "--store", "vs_d", "--context", "new.md"])
            self.assertEqual((args.topic, args.model, args.level), ("new", "new", "advanced"))
            self.assertEqual(args.store_ids, ["vs_c", "vs_d"])
            self.assertEqual(args.context, [Path("new.md")])
            args = cli.parse_args(["--config-file=config.toml", "exercise"])
            self.assertEqual(args.topic, "old")
            self.assertEqual(args.store_ids, ["vs_a", "vs_b"])

    def test_config_positionals_and_chat(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            config = base / "task.toml"
            config.write_text('command = "grade"\nchallenge = "task.md"\n'
                              'submission = ["a.py", "b.py"]', encoding="utf-8")
            args = cli.parse_args(["--config-file", str(config)])
            self.assertEqual(args.challenge, base / "task.md")
            self.assertEqual(args.submission, [base / "a.py", base / "b.py"])
            config.write_text('command = "store upload"\nid = "vs_1"\nfiles = ["*.pdf"]',
                              encoding="utf-8")
            args = cli.parse_args(["--config-file", str(config)])
            self.assertEqual((args.id, args.files), ("vs_1", [str(base / "*.pdf")]))
            config.write_text('id = "vs_2"', encoding="utf-8")
            args = cli.parse_args(["store", "upload", "--config-file", str(config), "a.md", "b.md"])
            self.assertEqual((args.id, args.files), ("vs_2", ["a.md", "b.md"]))
            config.write_text('stores = ["vs_1", "vs_2"]', encoding="utf-8")
            args = cli.parse_args(["chat", "--config-file", str(config)])
            self.assertEqual(args.store_ids, ["vs_1", "vs_2"])

    def test_bad_config_stops_before_creating_client(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder), patch.object(cli, "OpenAI") as client:
            for contents, message in [
                ('stores = [', "Invalid UTF-8 TOML"),
                ('stores = ["vs_a", 42]', "stores"),
                ('stores = []', "stores"),
                ('storse = "vs_1"', "Unknown setting"),
                ('command = "store upload"', "conflicts"),
                ('store = "vs_1"\nstores = "vs_2"', "only one"),
            ]:
                with self.subTest(contents=contents), redirect_stderr(io.StringIO()) as err:
                    Path("bad.toml").write_text(contents, encoding="utf-8")
                    self.assertEqual(cli.main(["lesson", "Topic", "--config-file", "bad.toml"]), 1)
                    self.assertIn(message, err.getvalue())
            client.assert_not_called()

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
