"""Server-side Hijri date helpers, as frappe/utils/dateutils.py is for Gregorian dates (docs/python/server-utils.md)."""

import frappe
from hijridate import Hijri

# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------


def validate_hijri_fields(doc, method=None):
	"""before_validate hook: check every Hijri Date field of a document and its rows, and store it as YYYY-MM-DD.

	Runs before the controller's validate and even with ignore_validate, as Frappe's own field checks do.
	"""
	for row in (doc, *doc.get_all_children()):
		for df in row.meta.get("fields", {"fieldtype": "Hijri Date"}):
			value = row.get(df.fieldname)
			if not value:
				continue
			label = frappe._(df.label or df.fieldname)
			if row.get("parentfield"):
				label = "{} {}".format(frappe._("Row #{0}:").format(row.idx), label)
			row.set(df.fieldname, validate_hijri_date(value, df.fieldname, label))


def validate_hijri_date(value, fieldname=None, label=None):
	"""Throw unless value is a real Hijri date written year-month-day; return it as YYYY-MM-DD.

	Every save calls this through validate_hijri_fields, so controllers need not call it.
	"""
	if not value:
		return value

	display = label or fieldname or frappe._("Hijri Date")

	# Step 1 — structural check: three groups of digits
	parts = str(value).strip().split("-")
	if len(parts) != 3 or not all(part.isdigit() for part in parts):
		frappe.throw(
			frappe._("{0}: invalid Hijri date {1!r}. Expected YYYY-MM-DD.").format(display, value),
			title=frappe._("Invalid Hijri Date"),
		)
	y, m, d = (int(part) for part in parts)

	# Step 2 — month range
	if not 1 <= m <= 12:
		frappe.throw(
			frappe._("{0}: month must be 1-12, got {1}.").format(display, m),
			title=frappe._("Invalid Hijri Date"),
		)

	# Step 3 — day range (Umm al-Qura when available, tabular fallback)
	max_day = _month_length(y, m)
	if not 1 <= d <= max_day:
		frappe.throw(
			frappe._("{0}: day {1} is out of range — Hijri month {2}/{3} has only {4} days.").format(
				display, d, m, y, max_day
			),
			title=frappe._("Invalid Hijri Date"),
		)

	return f"{y:04d}-{m:02d}-{d:02d}"


def format_hijri_date(value, fmt=None):
	"""Format a stored Hijri date (YYYY-MM-DD) to the configured display format.

	Mirrors frappe.utils.formatdate() for Gregorian dates.
	Called by the format_value patch in frappe_hijri.utils.formatters so that
	print formats, email templates, and REST responses show the display format
	rather than the raw storage format.

	Args:
		value: Stored date string in YYYY-MM-DD format.
		fmt:   Format string (e.g. "dd-mm-yyyy").  When None, reads from
		       Hijri Settings — same source as frappe.boot.hijri_date_format.

	Returns:
		Formatted string, or the original value if it cannot be parsed.
	"""
	if not value:
		return ""
	if fmt is None:
		from frappe_hijri import get_hijri_date_format

		fmt = get_hijri_date_format()
	try:
		parts = str(value).split("-")
		yyyy = parts[0]
		mm = parts[1].zfill(2)
		dd = parts[2].zfill(2)
	except (IndexError, AttributeError):
		return value

	return fmt.replace("yyyy", yyyy).replace("mm", mm).replace("dd", dd)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _month_length(year, month):
	"""Return the number of days in a Hijri month.

	Uses hijridate's Umm al-Qura table for 1343-1500 AH, and the tabular calendar
	outside it, as the browser does (public/js/utils/hijri_utils.js: hijriMonthDays).
	"""
	try:
		return Hijri(year, month, 1).month_length()
	except (ValueError, OverflowError):
		# Tabular approximation: odd months 30 days, even 29, month-12 leap 30
		if month == 12 and _is_leap_year(year):
			return 30
		return 30 if month % 2 == 1 else 29


def _is_leap_year(hy):
	"""Tabular Hijri leap-year check (30-year cycle)."""
	return (hy % 30) in {2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29}
