"""Route synthetic invoice extractions using independent text evidence."""

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

REFERENCE = re.compile(r"DEMO-[0-9]{4}")
TOTAL = re.compile(r"([A-Z]{3}) (0|[1-9][0-9]{0,8})\.([0-9]{2})")
CURRENCIES = {"BRL", "EUR", "USD"}


@dataclass(frozen=True)
class Decision:
    route: Literal["continue", "review"]
    reasons: tuple[str, ...]


def read_field(lines: list[str], label: str, reasons: list[str]) -> str | None:
    """Require exactly one labelled line. Never guess between two readings."""
    values = []
    for line in lines:
        key, separator, value = line.partition(":")
        if separator and key.strip().lower() == label:
            values.append(value.strip())
    if len(values) > 1:
        reasons.append(f"ambiguous_{label}")
    elif not values or not values[0]:
        reasons.append(f"missing_{label}")
    else:
        return values[0]
    return None


def validate(record: object) -> Decision:
    """Check one proposed extraction. Return reason codes without document text."""
    if not isinstance(record, dict):
        return Decision("review", ("invalid_record",))
    source = record.get("source_text")
    proposal = record.get("extracted")
    if not isinstance(source, str) or not source.strip():
        return Decision("review", ("missing_source",))
    if not isinstance(proposal, dict):
        return Decision("review", ("missing_extraction",))

    lines = source.splitlines()
    reasons: list[str] = []
    reference = read_field(lines, "reference", reasons)
    if reference is not None:
        if not REFERENCE.fullmatch(reference):
            reasons.append("invalid_source_reference")
        elif proposal.get("reference") != reference:
            reasons.append("reference_mismatch")

    total = read_field(lines, "total", reasons)
    if total is not None:
        match = TOTAL.fullmatch(total)
        if not match:
            reasons.append("invalid_source_total")
        else:
            currency, whole, fraction = match.groups()
            if currency not in CURRENCIES:
                reasons.append("unsupported_currency")
            elif proposal.get("currency") != currency:
                reasons.append("currency_mismatch")

            # Integer cents avoid rounding. In Python, bool is a subclass of int.
            cents = proposal.get("amount_cents")
            if type(cents) is not int or cents < 0:
                reasons.append("invalid_amount")
            elif cents != int(whole) * 100 + int(fraction):
                reasons.append("amount_mismatch")

    return Decision("review" if reasons else "continue", tuple(reasons))


def main(path: Path) -> None:
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise SystemExit("Expected a readable UTF-8 JSON file.") from None
    if not isinstance(records, list):
        raise SystemExit("Expected a JSON array of records.")
    for index, record in enumerate(records, start=1):
        print(json.dumps({"row": index, **asdict(validate(record))}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python validator.py examples.json")
    main(Path(sys.argv[1]))
