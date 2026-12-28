import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime

from split_bill import history
from split_bill.cli import main


class TempDirTest(unittest.TestCase):
    """Every test works in its own temporary folder, never on the real history.json."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "history.json")

    def write_raw(self, text):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(text)


class MakeEntryTest(unittest.TestCase):
    def test_builds_entry_with_date_total_and_ordered_shares(self):
        entry = history.make_entry(
            6000, {"Ana": 1500, "Luis": 3000, "Marta": 1500}, now=datetime(2026, 12, 10, 21, 5, 30)
        )
        self.assertEqual(
            entry,
            {
                "date": "2026-12-10T21:05:30",
                "total": 6000,
                "shares": [
                    {"name": "Ana", "cents": 1500},
                    {"name": "Luis", "cents": 3000},
                    {"name": "Marta", "cents": 1500},
                ],
            },
        )


class LoadAndSaveTest(TempDirTest):
    def entry(self, total=1000, day=1):
        return history.make_entry(total, {"Ana": total}, now=datetime(2026, 1, day, 12, 0))

    def test_missing_file_is_empty_history(self):
        self.assertEqual(history.load_history(self.path), [])

    def test_save_creates_file_and_load_reads_it_back(self):
        entry = self.entry()
        history.save_entry(entry, self.path)
        self.assertEqual(history.load_history(self.path), [entry])

    def test_save_appends_in_order(self):
        first, second = self.entry(1000, 1), self.entry(2000, 2)
        history.save_entry(first, self.path)
        history.save_entry(second, self.path)
        self.assertEqual(history.load_history(self.path), [first, second])

    def test_money_is_stored_as_integer_cents(self):
        history.save_entry(history.make_entry(1001, {"Ana": 501, "Luis": 500}), self.path)
        with open(self.path, encoding="utf-8") as file:
            data = json.load(file)
        self.assertIs(type(data[0]["total"]), int)
        self.assertTrue(all(type(s["cents"]) is int for s in data[0]["shares"]))

    def test_non_ascii_names_are_kept(self):
        history.save_entry(history.make_entry(100, {"Iván": 100}), self.path)
        with open(self.path, encoding="utf-8") as file:
            self.assertIn("Iván", file.read())

    def test_no_temp_files_left_behind(self):
        history.save_entry(self.entry(), self.path)
        self.assertEqual(os.listdir(self._tmp.name), ["history.json"])

    def test_invalid_json_raises_spanish_error(self):
        self.write_raw("{esto no es json")
        with self.assertRaises(ValueError) as context:
            history.load_history(self.path)
        self.assertIn("No se puede leer el historial", str(context.exception))

    def test_wrong_structure_raises_spanish_error(self):
        bad_documents = [
            "{}",
            "[1, 2]",
            '[{"date": "x", "total": 1.5, "shares": []}]',
            '[{"date": "x", "total": 100, "shares": [{"name": "Ana", "cents": "1"}]}]',
            '[{"total": 100, "shares": []}]',
        ]
        for text in bad_documents:
            with self.subTest(text=text):
                self.write_raw(text)
                with self.assertRaises(ValueError) as context:
                    history.load_history(self.path)
                self.assertIn("formato no válido", str(context.exception))

    def test_save_does_not_overwrite_a_corrupt_file(self):
        self.write_raw("{esto no es json")
        with self.assertRaises(ValueError):
            history.save_entry(self.entry(), self.path)
        with open(self.path, encoding="utf-8") as file:
            self.assertEqual(file.read(), "{esto no es json")


class FormatEntryTest(unittest.TestCase):
    def test_format_shows_date_total_and_each_person(self):
        entry = history.make_entry(
            1001, {"Ana": 250, "Luis": 501, "Marta": 250}, now=datetime(2026, 12, 10, 21, 5, 30)
        )
        self.assertEqual(
            history.format_entry(entry),
            [
                "2026-12-10 21:05 · Total: 10,01 €",
                "  Ana: 2,50 €",
                "  Luis: 5,01 €",
                "  Marta: 2,50 €",
            ],
        )


class CliHistoryTest(TempDirTest):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv, history_path=self.path)
        return code, out.getvalue(), err.getvalue()

    def test_without_save_nothing_is_written(self):
        code, _, _ = self.run_cli(["60", "Ana", "Luis"])
        self.assertEqual(code, 0)
        self.assertFalse(os.path.exists(self.path))

    def test_save_prints_split_and_stores_it(self):
        code, out, err = self.run_cli(["--save", "10,01", "Ana", "Luis:2", "Marta"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertTrue(out.startswith("Ana: 2,50 €\nLuis: 5,01 €\nMarta: 2,50 €\n"))
        self.assertIn("Reparto guardado", out)
        entries = history.load_history(self.path)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["total"], 1001)
        self.assertEqual(
            entries[0]["shares"],
            [
                {"name": "Ana", "cents": 250},
                {"name": "Luis", "cents": 501},
                {"name": "Marta", "cents": 250},
            ],
        )

    def test_save_flag_can_go_at_the_end(self):
        code, _, _ = self.run_cli(["60", "Ana", "Luis", "--save"])
        self.assertEqual(code, 0)
        self.assertEqual(len(history.load_history(self.path)), 1)

    def test_invalid_split_with_save_writes_nothing(self):
        code, out, err = self.run_cli(["--save", "abc", "Ana"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("Error:", err)
        self.assertFalse(os.path.exists(self.path))

    def test_save_on_corrupt_file_fails_and_keeps_it(self):
        self.write_raw("{roto")
        code, out, err = self.run_cli(["--save", "60", "Ana", "Luis"])
        self.assertEqual(code, 1)
        self.assertIn("Ana: 30,00 €", out)
        self.assertTrue(err.startswith("Error:"))
        with open(self.path, encoding="utf-8") as file:
            self.assertEqual(file.read(), "{roto")

    def test_history_when_empty(self):
        code, out, err = self.run_cli(["--history"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, "No hay repartos guardados.\n")

    def test_history_lists_saved_splits(self):
        history.save_entry(
            history.make_entry(6000, {"Ana": 3000, "Luis": 3000}, now=datetime(2026, 12, 9, 20, 0)),
            self.path,
        )
        history.save_entry(
            history.make_entry(1000, {"Marta": 1000}, now=datetime(2026, 12, 10, 14, 30)),
            self.path,
        )
        code, out, err = self.run_cli(["--history"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(
            out,
            "2026-12-09 20:00 · Total: 60,00 €\n"
            "  Ana: 30,00 €\n"
            "  Luis: 30,00 €\n"
            "\n"
            "2026-12-10 14:30 · Total: 10,00 €\n"
            "  Marta: 10,00 €\n",
        )

    def test_save_then_history_round_trip(self):
        self.run_cli(["--save", "12,50", "Ana", "Luis"])
        code, out, _ = self.run_cli(["--history"])
        self.assertEqual(code, 0)
        self.assertIn("Total: 12,50 €", out)
        self.assertIn("  Ana: 6,25 €", out)
        self.assertIn("  Luis: 6,25 €", out)

    def test_history_with_corrupt_file_shows_error(self):
        self.write_raw("[1]")
        code, out, err = self.run_cli(["--history"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("Error:"))

    def test_history_with_extra_arguments_is_rejected(self):
        for argv in (["--history", "60", "Ana"], ["--history", "--save"]):
            with self.subTest(argv=argv):
                code, out, err = self.run_cli(argv)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertIn("Uso:", err)

    def test_unknown_option_is_rejected(self):
        code, out, err = self.run_cli(["--guardar", "60", "Ana"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("opción desconocida", err)
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()
