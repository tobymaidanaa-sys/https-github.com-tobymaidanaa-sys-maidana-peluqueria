"""Read and write the history of saved splits (history.json). Money in cents (int)."""

import json
import os
import tempfile
from datetime import datetime

from split_bill.core import format_euros

DEFAULT_PATH = "history.json"


def make_entry(total, shares, now=None):
    """Build a history entry from the total (cents) and a {name: cents} dict."""
    if now is None:
        now = datetime.now()
    return {
        "date": now.isoformat(timespec="seconds"),
        "total": total,
        "shares": [{"name": name, "cents": cents} for name, cents in shares.items()],
    }


def _is_cents(value):
    return type(value) is int and value >= 0


def _is_valid_entry(entry):
    if not isinstance(entry, dict):
        return False
    if not isinstance(entry.get("date"), str) or not _is_cents(entry.get("total")):
        return False
    shares = entry.get("shares")
    if not isinstance(shares, list):
        return False
    return all(
        isinstance(share, dict)
        and isinstance(share.get("name"), str)
        and _is_cents(share.get("cents"))
        for share in shares
    )


def load_history(path=DEFAULT_PATH):
    """Return the list of saved entries. A missing file means an empty history.

    Raises ValueError (Spanish message) if the file cannot be read or is malformed.
    """
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError(f"No se puede leer el historial: {path}") from None
    if not isinstance(data, list) or not all(_is_valid_entry(entry) for entry in data):
        raise ValueError(f"El historial tiene un formato no válido: {path}")
    return data


def save_entry(entry, path=DEFAULT_PATH):
    """Append an entry to the history file (atomic write: temp file + replace).

    Never overwrites a file it cannot read: raises ValueError instead.
    """
    entries = load_history(path)
    entries.append(entry)
    directory = os.path.dirname(os.path.abspath(path))
    fd, temp_path = tempfile.mkstemp(dir=directory, prefix=".history-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(entries, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temp_path, path)
    except BaseException:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


def format_entry(entry):
    """Return the lines that show one entry: date and total, then each person."""
    date = entry["date"].replace("T", " ")[:16]
    lines = [f"{date} · Total: {format_euros(entry['total'])}"]
    for share in entry["shares"]:
        lines.append(f"  {share['name']}: {format_euros(share['cents'])}")
    return lines
