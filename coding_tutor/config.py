"""Explicit TOML defaults for a single coding-tutor invocation."""

import tomllib
from pathlib import Path


_TUTOR = {"level", "model", "stores", "context"}
_TOPIC = _TUTOR | {"topic", "output"}
_FIELDS = {
    "path": _TOPIC,
    "lesson": _TOPIC,
    "exercise": _TOPIC,
    "grade": _TUTOR | {"challenge", "submission", "output"},
    "chat": _TUTOR,
    "store create": {"name"},
    "store list": set(),
    "store files": {"id"},
    "store upload": {"id", "files"},
}


def load_config(path: Path, argv: list[str]) -> tuple[list[str], dict]:
    """Supply a missing command and validate defaults for the selected command."""
    try:
        values = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"{path}: Invalid UTF-8 TOML. {exc}") from exc

    command = values.pop("command", None)
    if command is not None:
        if not isinstance(command, str) or command not in _FIELDS:
            raise ValueError(f"{path}: Unknown command. Choose from {', '.join(_FIELDS)}.")
        if not argv or argv[0].startswith("-"):
            argv = [*command.split(), *argv]
    selected = " ".join(argv[:2] if argv[:1] == ["store"] else argv[:1])
    if command and selected != command:
        raise ValueError(f"{path}: Configured command '{command}' conflicts with '{selected}'.")
    if selected not in _FIELDS:
        raise ValueError(f"{path}: Specify a valid command in the file or on the command line.")

    if "store" in values:
        if "stores" in values:
            raise ValueError(f"{path}: Use only one of 'store' and 'stores'.")
        values["stores"] = values.pop("store")
    for key, value in values.items():
        if key not in _FIELDS[selected]:
            raise ValueError(f"{path}: Unknown setting '{key}' for {selected}.")
        multiple = key in {"stores", "context", "submission", "files"}
        items = value if multiple and isinstance(value, list) else [value]
        if not items or any(not isinstance(item, str) or not item.strip() for item in items):
            expected = "a string or array of strings" if multiple else "a string"
            raise ValueError(f"{path}: '{key}' requires {expected} with no empty values.")
        if key in {"context", "challenge", "submission", "output"}:
            items = [path.parent / item for item in items]
        elif key == "files":
            items = [str(path.parent / item) for item in items]
        values[key] = items if multiple else items[0]
    return argv, values
