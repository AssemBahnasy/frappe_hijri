# Timespan Filters

**File:** `frappe_hijri/utils/timespan.py`

Frappe turns a Timespan filter ("This Month", "Last 7 Days", ...) into a Gregorian `between`
(`frappe/utils/data.py: get_timespan_date_range`). A Hijri Date field stores Hijri text
(`1448-07-09`), which never falls between Gregorian dates, so the list came back empty without
an error. The app now gives a Hijri Date field a Hijri range instead.

## What each period means

| Period | On a Hijri Date field | Example, today 9 Rajab 1448 (18 Dec 2026) |
|---|---|---|
| Today, Yesterday, Tomorrow, Last / Next N Days | The same days as on a Date field, in Hijri | Today → `1448-07-09 .. 1448-07-09` |
| This / Last / Next Week | Frappe's week (System Settings' first day), in Hijri | the Gregorian week's 7 days |
| This / Last / Next Month | A whole Hijri month | This Month → `1448-07-01 .. 1448-07-30` (Rajab) |
| This / Last / Next Quarter | Hijri months 1–3, 4–6, 7–9, 10–12 | This Quarter → `1448-07-01 .. 1448-09-29` |
| Last / Next 6 Months | The two Hijri quarters before or after this one, as Frappe counts them | Last 6 Months → `1448-01-01 .. 1448-06-29` |
| This / Last / Next Year | A whole Hijri year | This Year → `1448-01-01 .. 1448-12-30` |

"Today" is the day in the system time zone (`frappe.utils.getdate()`). The Previous and Next
operators (dashboards) map to the same periods (`1 month` → month, `1 year` → year).

## Rules

| Rule | Enforced by |
|---|---|
| A period filter on a Hijri Date field becomes a `between` of Hijri dates | `patch_timespan_filters`: wraps `frappe.database.query.Engine._build_criterion_for_simple_filter` |
| Months, quarters and years are Hijri ones; month lengths are Umm al-Qura | `get_hijri_timespan_range`, `_hijri_months` (`date_utils._month_length`) |
| Days and weeks are Frappe's own range, converted | `get_hijri_timespan_range` (`get_timespan_date_range`) |
| Applied in requests and background jobs | `register_hijri_date_type_map` (`before_request`, `before_job` hooks) |

## Limits

- Only the query engine of `frappe.get_list` and the desk list (`frappe.model.qb_query`) is
  patched. The older `frappe.model.db_query` builds broken SQL for any `between` on a Hijri Date
  field, an explicit Hijri range included; nothing on the desk uses it for lists.
- A filter written as `child_table.field` keeps Frappe's Gregorian range; list filters on a child
  table arrive as the child's DocType and a plain field name, which is covered.
- Filters evaluated in Python (`frappe.utils.evaluate_filters`, used by Notification conditions,
  Document Naming Rules and the automation engine) are not changed.

The browser offers the same options as for a Date field (`public/js/ui/filters/hijri_filter_patch.js`,
see [Filter Integration](../javascript/filter.md)). Tests: `tests/test_timespan_filters.py`.
