import unittest

from split_bill.core import format_euros, parse_amount, parse_person, split


class ParseAmountTest(unittest.TestCase):
    def test_comma_decimal(self):
        self.assertEqual(parse_amount("12,50"), 1250)

    def test_dot_decimal(self):
        self.assertEqual(parse_amount("12.5"), 1250)

    def test_integer(self):
        self.assertEqual(parse_amount("60"), 6000)

    def test_invalid_text(self):
        with self.assertRaises(ValueError):
            parse_amount("abc")

    def test_negative(self):
        with self.assertRaises(ValueError):
            parse_amount("-5")

    def test_too_many_decimals(self):
        with self.assertRaises(ValueError):
            parse_amount("1,234")


class ParsePersonTest(unittest.TestCase):
    def test_name_without_weight_counts_as_one(self):
        self.assertEqual(parse_person("Ana"), ("Ana", 1))

    def test_name_with_weight(self):
        self.assertEqual(parse_person("Luis:2"), ("Luis", 2))

    def test_large_weight(self):
        self.assertEqual(parse_person("Luis:100"), ("Luis", 100))

    def test_splits_on_last_colon(self):
        self.assertEqual(parse_person("Dr:Ana:3"), ("Dr:Ana", 3))

    def test_rejects_invalid_weights_with_spanish_message(self):
        invalid = [
            "Luis:0",
            "Luis:-1",
            "Luis:1.5",
            "Luis:1,5",
            "Luis:abc",
            "Luis:",
            "Luis: 2",
            "Luis:+2",
        ]
        for text in invalid:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as context:
                    parse_person(text)
                message = str(context.exception)
                self.assertIn("Peso", message)
                self.assertIn("entero mayor que 0", message)

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            parse_person(":2")

    def test_strips_spaces_around_name(self):
        self.assertEqual(parse_person("Ana "), ("Ana", 1))
        self.assertEqual(parse_person("  Ana  "), ("Ana", 1))
        self.assertEqual(parse_person(" Luis :2"), ("Luis", 2))

    def test_rejects_name_that_is_only_spaces(self):
        with self.assertRaises(ValueError):
            parse_person("   ")

    def test_rejects_weight_with_more_than_4300_digits_in_spanish(self):
        text = "Luis:" + "9" * 5000
        with self.assertRaises(ValueError) as context:
            parse_person(text)
        message = str(context.exception)
        self.assertIn("Peso", message)
        self.assertIn("'Luis'", message)
        self.assertIn("demasiado largo", message)
        for english_word in ["Exceeds", "exceeds", "limit", "digits", "maximum"]:
            with self.subTest(word=english_word):
                self.assertNotIn(english_word, message)


class SplitTest(unittest.TestCase):
    def test_even_split(self):
        self.assertEqual(
            split(6000, ["Ana", "Luis", "Marta"]),
            {"Ana": 2000, "Luis": 2000, "Marta": 2000},
        )

    def test_uneven_split_gives_extra_cent_to_first_on_tie(self):
        self.assertEqual(
            split(1000, ["Ana", "Luis", "Marta"]),
            {"Ana": 334, "Luis": 333, "Marta": 333},
        )

    def test_shares_add_up_to_total_when_not_divisible(self):
        shares = split(1000, ["Ana", "Luis", "Marta"])
        self.assertEqual(sum(shares.values()), 1000)

    def test_one_cent_among_three_goes_to_first_person(self):
        self.assertEqual(
            split(1, ["Ana", "Luis", "Marta"]),
            {"Ana": 1, "Luis": 0, "Marta": 0},
        )

    def test_zero_total_gives_zero_shares(self):
        self.assertEqual(
            split(0, ["Ana", "Luis", "Marta"]),
            {"Ana": 0, "Luis": 0, "Marta": 0},
        )

    def test_single_person_pays_everything(self):
        self.assertEqual(split(1234, ["Ana"]), {"Ana": 1234})

    def test_single_person_with_weight_pays_everything(self):
        self.assertEqual(split(1234, ["Ana"], [5]), {"Ana": 1234})

    def test_no_people(self):
        with self.assertRaises(ValueError):
            split(1000, [])

    def test_weighted_split_60_euros_with_weights_1_2_1(self):
        self.assertEqual(
            split(6000, ["Ana", "Luis", "Marta"], [1, 2, 1]),
            {"Ana": 1500, "Luis": 3000, "Marta": 1500},
        )

    def test_weighted_shares_add_up_to_total_for_many_totals(self):
        people = ["Ana", "Luis", "Marta"]
        weights = [1, 2, 3]
        for total in range(0, 200):
            with self.subTest(total=total):
                shares = split(total, people, weights)
                self.assertEqual(sum(shares.values()), total)
                self.assertTrue(all(cents >= 0 for cents in shares.values()))

    def test_1001_cents_with_weights_1_2_3(self):
        self.assertEqual(
            split(1001, ["Ana", "Luis", "Marta"], [1, 2, 3]),
            {"Ana": 167, "Luis": 334, "Marta": 500},
        )

    def test_100_cents_among_seven_people_gives_extra_to_first_two(self):
        people = ["Ana", "Luis", "Marta", "Pablo", "Eva", "Iván", "Rosa"]
        shares = split(100, people, [1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(sum(shares.values()), 100)
        self.assertEqual(shares["Ana"], 15)
        self.assertEqual(shares["Luis"], 15)
        self.assertEqual(
            [shares[name] for name in people[2:]], [14, 14, 14, 14, 14]
        )

    def test_leftover_cent_goes_to_largest_remainder_not_first_person(self):
        # 10 cents, weights 3,2,1 over sum 6: Ana 5 (rem 0), Luis 3 (rem 2),
        # Marta 1 (rem 4). The leftover cent goes to Marta.
        self.assertEqual(
            split(10, ["Ana", "Luis", "Marta"], [3, 2, 1]),
            {"Ana": 5, "Luis": 3, "Marta": 2},
        )

    def test_remainder_tie_goes_to_earlier_person_in_list(self):
        self.assertEqual(
            split(1, ["Luis", "Ana"]),
            {"Luis": 1, "Ana": 0},
        )

    def test_weights_length_must_match_people(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", "Luis"], [1])

    def test_weight_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", "Luis"], [1, 0])

    def test_negative_weight_is_rejected(self):
        with self.assertRaises(ValueError):
            split(1000, ["Ana", "Luis"], [1, -2])

    def test_non_integer_weight_is_rejected(self):
        for weight in [1.5, 2.0, "2"]:
            with self.subTest(weight=weight):
                with self.assertRaises(ValueError):
                    split(1000, ["Ana", "Luis"], [1, weight])

    def test_exact_repeated_name_is_rejected(self):
        with self.assertRaises(ValueError) as context:
            split(1000, ["Ana", "Luis", "Ana"])
        self.assertEqual(str(context.exception), "Nombre repetido: 'Ana'")

    def test_repeated_name_ignores_case(self):
        with self.assertRaises(ValueError) as context:
            split(1000, ["Ana", "ana"])
        self.assertEqual(str(context.exception), "Nombre repetido: 'ana'")

    def test_repeated_name_is_rejected_when_weights_are_given(self):
        with self.assertRaises(ValueError) as context:
            split(1000, ["Ana", "Luis", "ANA"], [1, 2, 3])
        self.assertEqual(str(context.exception), "Nombre repetido: 'ANA'")

    def test_different_names_sharing_a_prefix_are_accepted(self):
        self.assertEqual(
            split(1000, ["Ana", "Ana Maria"]),
            {"Ana": 500, "Ana Maria": 500},
        )


class FormatEurosTest(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_euros(1250), "12,50 €")

    def test_small_amount(self):
        self.assertEqual(format_euros(5), "0,05 €")


if __name__ == "__main__":
    unittest.main()
