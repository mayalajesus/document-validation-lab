import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from validator import Decision, main, validate

TEXT = "Reference: DEMO-2001\nTotal: EUR 20.01"
FIELDS = {"reference": "DEMO-2001", "currency": "EUR", "amount_cents": 2001}


def check(text=TEXT, **changes):
    return validate({"source_text": text, "extracted": FIELDS | changes})


class ValidationTests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(check(), Decision("continue", ()))

    def test_subtotal_is_not_a_total(self):
        result = check(TEXT.replace("Total", "Subtotal"))
        self.assertEqual(result, Decision("review", ("missing_total",)))

    def test_repeated_total_is_ambiguous_even_if_values_agree(self):
        self.assertEqual(check(TEXT + "\ntotal: EUR 20.01").reasons, ("ambiguous_total",))

    def test_extra_reference(self):
        self.assertEqual(check(TEXT + "\nReference: DEMO-2002").reasons, ("ambiguous_reference",))

    def test_no_source(self):
        for source in [None, "", "  ", 42]:
            with self.subTest(source=source):
                self.assertEqual(check(source), Decision("review", ("missing_source",)))

    def test_missing_fields(self):
        self.assertEqual(validate({"source_text": TEXT}).reasons, ("missing_extraction",))
        self.assertEqual(validate(None).reasons, ("invalid_record",))
        self.assertEqual(validate({"source_text": TEXT, "extracted": {}}).route, "review")

    def test_never_accept_bool_string_float_or_negative(self):
        for value in [True, False, "1", 1.0, -1, None]:
            with self.subTest(value=value):
                result = check(TEXT.replace("20.01", "0.01"), amount_cents=value)
                self.assertEqual(result.reasons, ("invalid_amount",))

    def test_zero_and_one_cent(self):
        for cents in (0, 1):
            text = TEXT.replace("20.01", f"0.0{cents}")
            self.assertEqual(check(text, amount_cents=cents).route, "continue")

    def test_ambiguous_decimal_formats(self):
        for amount in ("20,01", "20.010", "2O.01", "20", "-20.01"):
            with self.subTest(amount=amount):
                self.assertEqual(check(TEXT.replace("20.01", amount)).reasons,
                                 ("invalid_source_total",))

    def test_collect_all_disagreements(self):
        result = check(reference="DEMO-9001", currency="BRL", amount_cents=200)
        self.assertEqual(result, Decision("review", (
            "reference_mismatch", "currency_mismatch", "amount_mismatch"
        )))

    def test_unsupported_currency(self):
        result = check(TEXT.replace("EUR", "XYZ"), currency="XYZ")
        self.assertEqual(result.reasons, ("unsupported_currency",))

    def test_invalid_reference_cannot_match_itself(self):
        self.assertEqual(check(TEXT.replace("DEMO-2001", "bad"), reference="bad").reasons,
                         ("invalid_source_reference",))

    def test_demo_outputs_only_routes_and_reason_codes(self):
        output = StringIO()
        with redirect_stdout(output):
            main(Path(__file__).with_name("examples.json"))
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual([row["route"] for row in rows], ["continue", "review", "review", "review"])
        self.assertEqual([row["reasons"] for row in rows],
                         [[], ["amount_mismatch"], ["ambiguous_total"], ["missing_total"]])
        self.assertNotIn("DEMO-", output.getvalue())
        self.assertTrue(all(set(row) == {"row", "route", "reasons"} for row in rows))


if __name__ == "__main__":
    unittest.main()
