"""CSV / XLSX import-export helpers for the MangoFlow admin.

CSV is supported via stdlib. XLSX requires openpyxl (optional dependency).
"""

from __future__ import annotations

import csv
import io
from typing import Any, Iterable


def _resolve(obj: Any, field: str) -> Any:
    value = obj
    for part in field.split("."):
        if value is None:
            return ""
        value = getattr(value, part, None)
    return "" if value is None else value


def export_queryset_csv(queryset: Iterable, fields: list[str]) -> str:
    """Render a queryset as CSV. `fields` are dotted attribute paths."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(fields)
    for obj in queryset:
        writer.writerow([_resolve(obj, f) for f in fields])
    return buf.getvalue()


def has_openpyxl() -> bool:
    try:
        import openpyxl  # noqa: F401
        return True
    except ImportError:
        return False


def export_queryset_xlsx(queryset: Iterable, fields: list[str]) -> bytes:
    """Render a queryset as an XLSX workbook. Requires openpyxl."""
    if not has_openpyxl():
        raise RuntimeError("openpyxl is required for XLSX export — pip install openpyxl")
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(fields)
    for obj in queryset:
        ws.append([_resolve(obj, f) for f in fields])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def import_csv(
    model,
    file_obj,
    mapping: dict[str, str] | None = None,
    validate: bool = False,
) -> dict[str, Any]:
    """Import rows from a CSV file into the given Django model.

    `mapping` lets you rename columns: {"csv_col": "model_field"}. If omitted,
    headers are used as-is.

    Returns a report dict {created, errors:[(row, message), ...]}.
    """
    text = file_obj.read()
    if isinstance(text, bytes):
        text = text.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    created = 0
    errors: list[tuple[int, str]] = []
    mapping = mapping or {}

    for row_index, row in enumerate(reader, start=2):  # row 1 = header
        cleaned = {mapping.get(k, k): v for k, v in row.items()}
        try:
            obj = model(**cleaned)
            if validate:
                obj.full_clean()
            obj.save()
            created += 1
        except Exception as e:
            errors.append((row_index, str(e)))

    return {"created": created, "errors": errors, "total": created + len(errors)}
