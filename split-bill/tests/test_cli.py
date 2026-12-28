import io
import re
import unittest
from contextlib import redirect_stderr, redirect_stdout

from split_bill.cli import main


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def _sum_printed_cents(out):
    """Parse "Nombre: X,YY €" lines and return the sum of the amounts in cents."""
    total = 0
    for line in out.splitlines():
        match = re.fullmatch(r"(.+): (\d+),(\d{2}) €", line)
        if match is None:
            raise AssertionError(f"Línea de salida inesperada: {line!r}")
        total += int(match.group(2)) * 100 + int(match.group(3))
    return total


class CliTest(unittest.TestCase):
    def test_splits_bill(self):
        code, out, _ = run(["60", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 20,00 €\nLuis: 20,00 €\nMarta: 20,00 €\n")

    def test_comma_amount(self):
        code, out, _ = run(["12,50", "Ana", "Luis"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 6,25 €\nLuis: 6,25 €\n")

    def test_missing_people(self):
        code, out, err = run(["60"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Uso:", err)

    def test_invalid_amount(self):
        code, out, err = run(["abc", "Ana"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Error:", err)

    def test_weighted_person_pays_double(self):
        code, out, err = run(["60", "Ana", "Luis:2", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "Ana: 15,00 €\nLuis: 30,00 €\nMarta: 15,00 €\n")

    def test_uneven_split_prints_extra_cent_to_first_person(self):
        code, out, _ = run(["10", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 3,34 €\nLuis: 3,33 €\nMarta: 3,33 €\n")

    def test_single_person_pays_whole_bill(self):
        code, out, _ = run(["10", "Ana"])
        self.assertEqual(code, 0)
        self.assertEqual(out, "Ana: 10,00 €\n")

    def test_invalid_weight_zero(self):
        code, out, err = run(["60", "Ana", "Luis:0"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error:"))

    def test_invalid_weight_decimal_comma(self):
        code, out, err = run(["60", "Ana", "Luis:1,5"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error:"))

    def test_repeated_name_is_rejected(self):
        # "Ana " is trimmed by parse_person, so the message shows 'Ana'.
        cases = [
            (["10", "Ana", "Ana"], "'Ana'"),
            (["60", "Ana", "Luis:2", "ana"], "'ana'"),
            (["60", "Ana", "Ana "], "'Ana'"),
        ]
        for argv, shown_name in cases:
            with self.subTest(argv=argv):
                code, out, err = run(argv)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Error:"))
                self.assertIn("Nombre repetido", err)
                self.assertIn(shown_name, err)

    def test_name_with_trailing_spaces_is_trimmed_in_output(self):
        code, out, err = run(["60", "Ana ", "Luis"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "Ana: 30,00 €\nLuis: 30,00 €\n")

    def test_invalid_weights_are_rejected_with_spanish_messages(self):
        cases = [
            ("Luis:-1", "Luis"),
            ("Luis:abc", "Luis"),
            ("Luis:", "Luis"),
        ]
        for person, name in cases:
            with self.subTest(person=person):
                code, out, err = run(["60", "Ana", person])
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Error:"))
                self.assertIn("Peso", err)
                self.assertIn(f"'{name}'", err)
                self.assertIn("entero mayor que 0", err)

    def test_empty_name_with_weight_is_rejected(self):
        code, out, err = run(["60", "Ana", ":2"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error:"))
        self.assertIn("nombre", err)

    def test_weighted_split_with_leftover_cents_adds_up_exactly(self):
        # 1001 cents, weights 1,2,1 (sum 4): base shares 250, 500, 250 (sum 1000).
        # Remainders: Ana 1, Luis 2, Marta 1. The leftover cent goes to the
        # largest remainder, Luis: 501.
        code, out, err = run(["10,01", "Ana", "Luis:2", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "Ana: 2,50 €\nLuis: 5,01 €\nMarta: 2,50 €\n")
        self.assertEqual(_sum_printed_cents(out), 1001)

    def test_even_weights_with_leftover_cents_give_ties_to_first_people(self):
        # 1001 cents among 3 people with weight 1: base 333 each (sum 999),
        # remainders all 2. Two leftover cents go to the first two in the list.
        code, out, err = run(["10,01", "Ana", "Luis", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "Ana: 3,34 €\nLuis: 3,34 €\nMarta: 3,33 €\n")
        self.assertEqual(_sum_printed_cents(out), 1001)


if __name__ == "__main__":
    unittest.main()
