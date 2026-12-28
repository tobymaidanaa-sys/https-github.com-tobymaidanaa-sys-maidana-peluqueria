"""Core logic for splitting a bill. Money is always handled in cents (int)."""

from decimal import Decimal, InvalidOperation


def parse_amount(text):
    """Convert "12,50" or "12.5" into cents (int). Raises ValueError if invalid."""
    normalized = text.strip().replace(",", ".")
    try:
        value = Decimal(normalized)
    except InvalidOperation:
        raise ValueError(f"Importe no válido: {text!r}") from None
    if not value.is_finite() or value < 0:
        raise ValueError(f"Importe no válido: {text!r}")
    cents = value * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"Importe con más de dos decimales: {text!r}")
    return int(cents)


def parse_person(text):
    """Convert "Luis:2" into ("Luis", 2); "Ana" into ("Ana", 1).

    Splits on the LAST ':'. Raises ValueError if the name is empty or the
    weight is not an integer > 0 (ASCII digits only).
    """
    if ":" in text:
        name, weight_text = text.rsplit(":", 1)
    else:
        name, weight_text = text, None
    name = name.strip()
    if not name:
        raise ValueError(f"El nombre no puede estar vacío: {text!r}")
    if weight_text is None:
        return name, 1
    if not (weight_text.isascii() and weight_text.isdigit()):
        raise ValueError(
            f"Peso no válido para {name!r}: {weight_text!r} (debe ser un entero mayor que 0)"
        )
    try:
        weight = int(weight_text)
    except ValueError:
        # e.g. more than 4300 digits (int max str digits limit)
        raise ValueError(
            f"Peso no válido para {name!r}: demasiado largo (debe ser un entero mayor que 0)"
        ) from None
    if weight <= 0:
        raise ValueError(
            f"Peso no válido para {name!r}: {weight_text!r} (debe ser un entero mayor que 0)"
        )
    return name, weight


def split(total, people, weights=None):
    """Return a dict with what each person pays, in cents.

    Base share is total * weight // sum(weights); leftover cents go one by one
    to the largest remainders (ties: earlier in the list). Integer math only.
    """
    if not people:
        raise ValueError("Hace falta al menos una persona.")
    seen = set()
    for person in people:
        key = person.casefold()
        if key in seen:
            raise ValueError(f"Nombre repetido: {person!r}")
        seen.add(key)
    if weights is None:
        weights = [1] * len(people)
    if len(weights) != len(people):
        raise ValueError("Debe haber un peso por cada persona.")
    for weight in weights:
        if type(weight) is not int or weight <= 0:
            raise ValueError(f"Peso no válido: {weight!r} (debe ser un entero mayor que 0)")
    weight_sum = sum(weights)
    shares = [total * w // weight_sum for w in weights]
    remainders = [total * w % weight_sum for w in weights]
    leftover = total - sum(shares)
    order = sorted(range(len(people)), key=lambda i: (-remainders[i], i))
    for i in order[:leftover]:
        shares[i] += 1
    return dict(zip(people, shares))


def format_euros(cents):
    """Format cents as "12,50 €"."""
    return f"{cents // 100},{cents % 100:02d} €"
