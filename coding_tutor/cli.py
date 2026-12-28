"""Command-line interface for the coding tutor."""

import argparse
import glob
import json
import os
import re
import sys
from functools import partial
from pathlib import Path

from dotenv import dotenv_values
from openai import APIStatusError, OpenAI, OpenAIError

from .config import load_config
from .tutor import answer


PROJECT_ENV = Path(__file__).resolve().parents[1] / ".env"


def api_key() -> str:
    key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not key and PROJECT_ENV.is_file():
        values = dotenv_values(PROJECT_ENV, encoding="utf-8-sig", interpolate=False)
        key = (values.get("OPENAI_API_KEY") or "").strip()
    if not key:
        raise ValueError(f"Set OPENAI_API_KEY in {PROJECT_ENV} or in your environment.")
    return key


def config_parser() -> argparse.ArgumentParser:
    options = argparse.ArgumentParser(prog="coding-tutor", add_help=False, allow_abbrev=False)
    options.add_argument("--config-file", type=Path, action="append", metavar="FILE",
                         help="Read command arguments from an explicitly selected TOML file.")
    return options


def parser(defaults: dict | None = None) -> argparse.ArgumentParser:
    defaults = defaults or {}
    make_parser = partial(argparse.ArgumentParser, parents=[config_parser()], allow_abbrev=False)
    cli = make_parser(prog="coding-tutor", description="Learn to code with an OpenAI tutor.")

    def positional(cmd, key, *, many=False, **kwargs):
        if key in defaults:
            kwargs.update(nargs="*" if many else "?", default=defaults[key])
        elif many:
            kwargs["nargs"] = "+"
        cmd.add_argument(key, **kwargs)

    commands = cli.add_subparsers(dest="command", required=True, parser_class=make_parser)
    descriptions = {
        "lesson": "Create a lesson plan.",
        "exercise": "Create a focused coding challenge with a grading rubric.",
        "grade": "Review a submission against its challenge and rubric.",
        "path": "Suggest a sequence of projects for a learning goal.",
        "chat": "Start a tutoring conversation.",
    }
    model = defaults.get("model") or os.getenv("CODING_TUTOR_MODEL") or "gpt-5.4-mini"
    for name, description in descriptions.items():
        cmd = commands.add_parser(name, help=description, description=description)
        if name == "grade":
            if "challenge" in defaults and "submission" not in defaults:
                cmd.set_defaults(challenge=defaults["challenge"])
            else:
                positional(cmd, "challenge", type=Path, help="Challenge description and optional rubric.")
            positional(cmd, "submission", many=True, type=Path, help="Submitted source file(s).")
        elif name != "chat":
            positional(cmd, "topic", help="Topic or goal, including any time or language constraints.")
        cmd.add_argument("--level", default=defaults.get("level"),
                         help="Learner experience, e.g. 'Python beginner'.")
        cmd.add_argument("--context", action="append", type=Path, metavar="FILE",
                         help="Include a UTF-8 plan, grade or other text file. Repeat as needed.")
        cmd.add_argument("--store", action="append", dest="store_ids", metavar="ID",
                         help="Repeat to search multiple vector stores. Overrides CODING_TUTOR_STORE.")
        cmd.add_argument("--model", default=model,
                         help="Override CODING_TUTOR_MODEL (default: gpt-5.4-mini).")
        if name != "chat":
            cmd.add_argument("-o", "--output", type=Path, default=defaults.get("output"),
                             help="Save Markdown to a new file.")

    store = commands.add_parser("store", help="Manage OpenAI vector stores and source documents.")
    actions = store.add_subparsers(dest="action", required=True, parser_class=make_parser)
    create = actions.add_parser("create", help="Create a library and print its store ID.")
    positional(create, "name")
    actions.add_parser("list", help="List available stores.")
    upload = actions.add_parser("upload", help="Upload local documents and wait for indexing.")
    if "id" in defaults and "files" not in defaults:
        upload.set_defaults(id=defaults["id"])
    else:
        positional(upload, "id", help="Vector store ID.")
    positional(upload, "files", many=True, metavar="FILE_OR_PATTERN",
               help='Local files or patterns such as "*.pdf" or "notes/**/*.md".')
    files = actions.add_parser("files", help="List file IDs and indexing status.")
    positional(files, "id", help="Vector store ID.")
    return cli


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    # Read only an explicit --config-file before argparse checks required positionals.
    options, remaining = config_parser().parse_known_args(argv)
    defaults = {}
    if options.config_file:
        if len(options.config_file) != 1:
            raise ValueError("Specify --config-file only once.")
        remaining, defaults = load_config(options.config_file[0], remaining)
    args = parser(defaults).parse_args(remaining)
    if args.command != "store":
        # CLI repeats replace a configured list, instead of appending to it.
        args.store_ids = args.store_ids or defaults.get("stores")
        args.context = args.context or defaults.get("context", [])
    return args


def document(path: Path) -> dict:
    try:
        return {"filename": str(path), "text": path.read_text(encoding="utf-8-sig")}
    except UnicodeDecodeError as exc:
        raise ValueError(f"Expected UTF-8 text in {path}. Use store upload for PDFs.") from exc


def upload_paths(inputs: list[str]) -> list[Path]:
    """Validate the whole batch and keep the first occurrence of each file."""
    paths = {}
    for value in inputs:
        path = Path(value)
        if path.is_file():
            matches = [path]
        elif any(char in value for char in "*?["):
            matches = sorted(p for p in map(Path, glob.iglob(value, recursive=True)) if p.is_file())
            if not matches:
                raise ValueError(f"No files matched pattern: {value}")
        else:
            raise ValueError(f"Missing document: {path}")
        for match in matches:
            paths.setdefault(match.resolve(), match)
    return list(paths.values())


def manage_store(client: OpenAI, args: argparse.Namespace) -> None:
    stores = client.vector_stores
    if args.action == "create":
        print(stores.create(name=args.name).id)
    elif args.action == "list":
        for store in stores.list():
            print(f"{store.id}\t{store.name}")
    elif args.action == "files":
        for item in stores.files.list(vector_store_id=args.id):
            print(f"{item.id}\t{item.status}")
    elif args.action == "upload":
        for path in upload_paths(args.files):
            print(f"Indexing {path.name}...", file=sys.stderr)
            with path.open("rb") as stream:
                item = stores.files.upload_and_poll(vector_store_id=args.id, file=stream)
            if item.status != "completed":
                detail = item.last_error.message if item.last_error else item.status
                raise ValueError(f"Indexing {path.name} ({item.id}) ended with {detail}.")
            print(f"{item.id}\t{path.name}\tcompleted", flush=True)


def teach(client: OpenAI, args: argparse.Namespace) -> None:
    if args.store_ids:
        store_ids = list(dict.fromkeys(args.store_ids))
    else:
        default_store = os.getenv("CODING_TUTOR_STORE")
        store_ids = [default_store] if default_store else []

    request = {}
    if args.level:
        request["experience"] = args.level
    if args.context:
        request["background_material"] = [document(path) for path in args.context]
    if args.command == "grade":
        request["challenge"] = document(args.challenge)
        request["submission"] = [document(path) for path in args.submission]
    elif args.command != "chat":
        request["topic"] = args.topic

    messages = []
    if request:
        messages.append({"role": "user", "content": json.dumps(request, ensure_ascii=False)})
    if args.command == "chat":
        print("Coding tutor ready. Type /exit to finish.", file=sys.stderr)
        while True:
            try:
                question = input("You> ").strip()
            except EOFError:
                return
            if question == "/exit":
                return
            if question:
                messages.append({"role": "user", "content": question})
                reply = answer(client, "chat", args.model, messages, store_ids, query=question)
                print(reply, end="\n\n", flush=True)
                messages.append({"role": "assistant", "content": reply})
    else:
        if args.output and args.output.exists():
            raise ValueError(f"Output file already exists: {args.output}")
        query = request["challenge"]["text"] if args.command == "grade" else args.topic
        reply = answer(client, args.command, args.model, messages, store_ids, query=query)
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                print(reply, file=out)
            print(f"Saved {args.output}", file=sys.stderr)
        else:
            print(reply)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        with OpenAI(api_key=api_key()) as client:
            if args.command == "store":
                manage_store(client, args)
            else:
                teach(client, args)
    except APIStatusError as exc:
        # API error bodies can include excerpts of the request or credentials.
        detail = exc.code or exc.response.reason_phrase
        if isinstance(exc.param, str) and re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_.\[\]]{0,99}", exc.param):
            detail += f", parameter {exc.param}"
        print(f"OpenAI request failed (HTTP {exc.status_code}, {detail}).", file=sys.stderr)
        return 1
    except (ValueError, OSError, OpenAIError) as exc:
        print(f"coding-tutor: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    return 0
