# Server Utilities

---

## `utils/date_utils.py`

Mirrors `frappe/utils/dateutils.py` for Gregorian dates.

### `validate_hijri_date(value, fieldname=None, label=None)`

Validates a stored Hijri date (`YYYY-MM-DD`) and throws `frappe.ValidationError` on failure.

Call from a DocType controller's `validate()` method to enforce integrity at the server boundary — necessary because the JS form control validates interactively but can be bypassed by Data Importer, REST API, or bench scripts.

```python
from frappe_hijri.utils.date_utils import validate_hijri_date

class MyDoc(Document):
    def validate(self):
        validate_hijri_date(
            self.birth_date_hijri,
            fieldname="birth_date_hijri",
            label=self.meta.get_field("birth_date_hijri").label,
        )
```

Checks in order: structural format (`YYYY-MM-DD`) → month range (1–12) → day within month length (Umm al-Qura when available, tabular fallback otherwise).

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
