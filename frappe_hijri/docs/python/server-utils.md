# Server Utilities

---

## `utils/date_utils.py`

Mirrors `frappe/utils/dateutils.py` for Gregorian dates.

### `validate_hijri_fields(doc, method=None)`

Checks every Hijri Date field of a document and of its child rows on every save, on any DocType of any app
(`doc_events` `"*"` → `before_validate` in `hooks.py`). Controllers need no code of their own.

| Rule | Why |
|------|-----|
| A value that is not a real Hijri date stops the save with "Invalid Hijri Date"; a row's message starts "Row #n:" | The browser control checks dates, but Data Import, the REST API and scripts skip it |
| A valid value is stored as `YYYY-MM-DD` (`1448-7-9` → `1448-07-09`) | The column is text: sorting and range filters need one form |
| Runs on `before_validate`, before the controller's `validate`, and even with `flags.ignore_validate` | Frappe checks its own field types on every save the same way (`model/document.py: _validate`) |
| Runs during Data Import (`frappe.flags.in_import`) | Imports are the main way a bad value gets in |

### `validate_hijri_date(value, fieldname=None, label=None)`

Throws `frappe.ValidationError` unless `value` is a real Hijri date, and returns it as `YYYY-MM-DD`. Checks in order:
three groups of digits → month 1–12 → day within the month's length (Umm al-Qura when available, tabular fallback
otherwise). Display formats such as `09-07-1448` are refused: values are stored year first.

### `format_hijri_date(value, fmt=None)`

Converts a stored `YYYY-MM-DD` to the configured display format. When `fmt` is `None`, reads from Hijri Settings — the same source as `frappe.boot.hijri_date_format`.

Mirrors `frappe.utils.formatdate()` for Gregorian dates. Used internally by `utils/formatters.py`.

---

## `utils/formatters.py`

### `patch_format_value()`

Wraps `frappe.utils.formatters.format_value` so `"Hijri Date"` fields get `format_hijri_date()`, as its `"Date"` branch formats Gregorian dates. Frappe binds `frappe.format_value` and its alias `frappe.format` when it loads, so the patch also rebinds every module name that still holds the original function.

Called once per process by `register_hijri_date_type_map()` in `__init__.py`. Idempotent via a module-level `_patched` sentinel.

**Surfaces covered** (`tests/test_print_format.py`):

| Surface | How Frappe formats the value |
|---------|------------------------------|
| Standard print format | `doc.get_formatted()` (`templates/print_formats/standard_macros.html`) |
| Print Format Builder | `doc.get_formatted()` (`templates/print_format/macros/Data.html`, the fallback for a field type with no macro) |
| Jinja print formats, email and notification templates | `frappe.format_value()` / `frappe.format()` (`utils/safe_exec.py: render_safe_globals`) |
| Report PDFs | `frappe.format()` (`utils/print_format.py: download_report_pdf`) |

The desk (forms, lists, reports in the browser) formats with `frappe.form.formatters.HijriDate` (`public/js/formatters.js`). REST responses (`/api/resource`) return the stored `YYYY-MM-DD`, as they do for Date fields.
