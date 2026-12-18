"""Preview only. No files or user records are persisted."""

import csv
import io
import math
import re
from datetime import date

from fastapi import HTTPException

from research.src.data import ALIASES

FIELDS = [
    "sku_id",
    "sku_name",
    "category",
    "sub_category",
    "colour",
    "material",
    "price_inr",
    "price_band",
    "brand_tier",
    "launch_date",
    "launch_month",
    "marketing_spend_flag",
]


def preview(snapshot, text):
    attrs = snapshot["history"]["attrs"]
    seen = set(attrs.index)
    vocab = {
        key: set(attrs[key])
        for key in (
            "category",
            "sub_category",
            "material",
            "colour",
            "price_band",
            "brand_tier",
        )
    }
    pairs = set(zip(attrs.category, attrs.sub_category))

    def clean(s):
        s = s.strip().lower()
        return ALIASES.get(s, s)

    rows = []
    try:
        reader = csv.reader(io.StringIO(text.lstrip("\ufeff")), strict=True)
        if next(reader, None) != FIELDS:
            raise HTTPException(422, "Use the template header in the original order.")
        for i, raw in enumerate(reader, 2):
            if not raw or not any(cell.strip() for cell in raw):
                continue
            if i > 151:
                raise HTTPException(422, "Limit the file to 150 products.")
            if len(raw) != len(FIELDS):
                rows.append(
                    {
                        "row": i,
                        "sku": "",
                        "name": "",
                        "errors": ["Incorrect column count"],
                        "warnings": [],
                    }
                )
                continue
            r = {k: v.strip() for k, v in zip(FIELDS, raw, strict=True)}
            errors = ["Missing " + k for k, v in r.items() if not v]
            warnings = []
            sku = r["sku_id"].upper()
            if sku in seen or sku in snapshot["history"]["known"]:
                errors.append("Duplicate SKU")
            seen.add(sku)
            if not re.fullmatch(r"[A-Z0-9_-]{1,48}", sku):
                errors.append("Check SKU format")
            try:
                price = float(r["price_inr"])
                if not math.isfinite(price) or price <= 0:
                    raise ValueError
            except ValueError:
                errors.append("Use a positive INR price")
            if r["marketing_spend_flag"] not in ("0", "1"):
                errors.append("Campaign must be 0 or 1")
            try:
                start = date.fromisoformat(r["launch_date"])
                if (
                    start.isoformat() != r["launch_date"]
                    or start.weekday()
                    or not "2026-07-06" <= start.isoformat() <= "2026-09-28"
                    or int(r["launch_month"]) != start.month
                ):
                    raise ValueError
            except ValueError:
                errors.append("Use a Monday in the launch window and a matching month")
            for k, values in vocab.items():
                if clean(r[k]) not in values:
                    (warnings if k in ("material", "colour") else errors).append(
                        "Unseen " + k
                    )
            if (clean(r["category"]), clean(r["sub_category"])) not in pairs:
                errors.append("Check category and subcategory combination")
            rows.append(
                {
                    "row": i,
                    "sku": sku,
                    "name": r["sku_name"],
                    "errors": errors,
                    "warnings": warnings,
                }
            )
    except csv.Error as exc:
        raise HTTPException(422, "Malformed CSV. Check quotation marks.") from exc
    if not rows:
        raise HTTPException(422, "Add at least one product.")
    return {"snapshot": snapshot["public"]["snapshot"], "rows": rows}
