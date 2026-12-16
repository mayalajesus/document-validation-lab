# Document Validation Lab

[Português](README.pt-BR.md) · [Python code](validator.py) · [Tests](test_validator.py) · [Portfolio](https://mayalajesus.github.io/)

An invoice says **BRL 1,250.00**. A model returns **BRL 125.00**. Both values look plausible. Should the workflow save the record?

This small Python project checks a proposed extraction against labelled text. It routes uncertain records to a reviewer and tells them which field needs attention. It runs offline with four fictional invoices and no dependencies outside the standard library.

## Run the example

Use Python 3.10 or newer from the repository root.

```sh
python validator.py examples.json
python -m unittest -v
```

| [Example](examples.json) | Evidence | Route | Reason |
| --- | --- | --- | --- |
| 1 | Reference, currency and amount agree | `continue` | All checks passed |
| 2 | Extracted amount is ten times too small | `review` | `amount_mismatch` |
| 3 | Two lines claim to be the total | `review` | `ambiguous_total` |
| 4 | No total in the source | `review` | `missing_total` |

Try changing `amount_cents` in the second record from `12500` to `125000`. Run the first command again. Only row 2 should change. Restore the fixture before running the regression tests.

## Where this fits

```mermaid
flowchart LR
  A[Source text] --> C{Validate fields}
  B[Proposed extraction] --> C
  C -->|All checks pass| D[Continue workflow]
  C -->|Issue found| E[Human review]
```

- **Evidence.** Each source needs a unique `Reference:` and `Total:` line. The parser ignores subtotals and flags duplicate fields, even if they agree.
- **Money.** Integer cents avoid floating-point comparisons. This example accepts BRL, EUR and USD, a decimal point, two fractional digits and no thousands separators.
- **Review.** The CLI emits one JSON object per input row. Each object contains the row number, route and reason codes. The caller keeps the original records.

## Scope

This is a standalone teaching example using synthetic inputs. It demonstrates the validation step after OCR or model inference. It makes no network calls, runs no model and contains no production code or client data.

A matching result means the proposed fields agree with the supplied text. OCR and the model could still share the same mistake. A production evaluation would compare both against independently reviewed documents.

[Read the related Document Pipeline case study](https://mayalajesus.github.io/projects/document-pipeline/)
