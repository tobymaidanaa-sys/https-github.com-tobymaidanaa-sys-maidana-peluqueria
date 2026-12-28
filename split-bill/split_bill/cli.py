"""Command-line interface: python -m split_bill 60 Ana Luis:2 Marta (weight after ":" is optional)

--save stores the split in history.json; --history lists the saved splits.
"""

import sys

from split_bill import history
from split_bill.core import format_euros, parse_amount, parse_person, split

USAGE = (
    "Uso: python -m split_bill [--save] IMPORTE PERSONA[:PESO] [PERSONA[:PESO] ...]\n"
    "     python -m split_bill --history"
)
OPTIONS = {"--save", "--history"}


def show_history(history_path):
    try:
        entries = history.load_history(history_path)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if not entries:
        print("No hay repartos guardados.")
        return 0
    for index, entry in enumerate(entries):
        if index:
            print()
        for line in history.format_entry(entry):
            print(line)
    return 0


def main(argv=None, history_path=None):
    if argv is None:
        argv = sys.argv[1:]
    if history_path is None:
        history_path = history.DEFAULT_PATH
    options = {arg for arg in argv if arg in OPTIONS}
    args = [arg for arg in argv if arg not in OPTIONS]
    unknown = [arg for arg in args if arg.startswith("--")]
    if unknown:
        print(f"Error: opción desconocida: {unknown[0]}", file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    if "--history" in options:
        if args or "--save" in options:
            print(USAGE, file=sys.stderr)
            return 2
        return show_history(history_path)
    if len(args) < 2:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        total = parse_amount(args[0])
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    try:
        parsed = [parse_person(arg) for arg in args[1:]]
        shares = split(total, [name for name, _ in parsed], [weight for _, weight in parsed])
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    for person, cents in shares.items():
        print(f"{person}: {format_euros(cents)}")
    if "--save" in options:
        try:
            history.save_entry(history.make_entry(total, shares), history_path)
        except ValueError as error:
            print(f"Error: no se ha guardado el reparto. {error}", file=sys.stderr)
            return 1
        except OSError:
            print(f"Error: no se ha podido escribir en {history_path}", file=sys.stderr)
            return 1
        print(f"Reparto guardado en {history_path}")
    return 0
