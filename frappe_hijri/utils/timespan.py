"""Timespan filters (This Month, Last Week, ...) on Hijri Date fields, which Frappe compares with Gregorian dates.

Months, quarters and years are Hijri ones; days and weeks are Frappe's own, written in Hijri (docs/python/timespan.md).
"""

import frappe
from frappe.utils import get_timespan_date_range, getdate
from hijridate import Gregorian

from frappe_hijri.utils.date_utils import _month_length

PERIOD_OPERATORS = ("timespan", "previous", "next")

# The values of the Previous and Next operators, as frappe/model/db_query.py: get_date_range names them.
_PERIOD_OF = {
	"1 week": "week",
	"1 month": "month",
	"3 months": "quarter",
	"6 months": "6 months",
	"1 year": "year",
}
_DIRECTION_OF = {"previous": "last", "next": "next"}

# Months counted from the current month's start, as (first, last) offsets; quarter and year spans are
# relative to the start of the current quarter or year. "6 months" mirrors Frappe: two whole quarters.
_MONTH_SPANS = {
	"last month": ("month", -1, -1),
	"this month": ("month", 0, 0),
	"next month": ("month", 1, 1),
	"last quarter": ("quarter", -3, -1),
	"this quarter": ("quarter", 0, 2),
	"next quarter": ("quarter", 3, 5),
	"last 6 months": ("quarter", -6, -1),
	"next 6 months": ("quarter", 3, 8),
	"last year": ("year", -12, -1),
	"this year": ("year", 0, 11),
	"next year": ("year", 12, 23),
}

_patched = False


def get_hijri_timespan_range(operator: str, value: str) -> tuple[str, str] | None:
	"""Return the Hijri (from, to) dates, YYYY-MM-DD, of a timespan, previous or next filter value."""
	operator = operator.lower()
	timespan = (
		value if operator == "timespan" else f"{_DIRECTION_OF[operator]} {_PERIOD_OF.get(value, value)}"
	)
	timespan = (timespan or "").lower()

	if timespan in _MONTH_SPANS:
		return _hijri_months(*_MONTH_SPANS[timespan])

	# Days and weeks are the same days in both calendars: Frappe's range, written in Hijri.
	gregorian = get_timespan_date_range(timespan)
	if not gregorian:
		return None
	return tuple(Gregorian.fromdate(getdate(day)).to_hijri().isoformat() for day in gregorian)


def _hijri_months(unit: str, first: int, last: int) -> tuple[str, str]:
	today = Gregorian.fromdate(getdate()).to_hijri()
	# year * 12 + month index, so divmod() gives back (year, month - 1)
	start = today.year * 12 + today.month - 1
	if unit == "quarter":
		start -= (today.month - 1) % 3
	elif unit == "year":
		start -= today.month - 1

	first_year, first_month = divmod(start + first, 12)
	last_year, last_month = divmod(start + last, 12)
	last_day = _month_length(last_year, last_month + 1)
	return (
		f"{first_year:04d}-{first_month + 1:02d}-01",
		f"{last_year:04d}-{last_month + 1:02d}-{last_day:02d}",
	)


def patch_timespan_filters():
	"""Make the query engine compare a Hijri Date field's period filters with Hijri dates.

	Wraps frappe.database.query.Engine._build_criterion_for_simple_filter, used by frappe.get_list and the desk.
	"""
	global _patched
	if _patched:
		return
	_patched = True

	from frappe.database.query import Engine

	original = Engine._build_criterion_for_simple_filter

	def _build_criterion_for_simple_filter(self, field, value, operator="=", doctype=None):
		if (
			isinstance(operator, str)
			and operator.lower() in PERIOD_OPERATORS
			and _is_hijri_date_field(doctype or self.doctype, field)
		):
			hijri_range = get_hijri_timespan_range(operator, value)
			if hijri_range:
				value, operator = list(hijri_range), "between"
		return original(self, field, value, operator, doctype)

	Engine._build_criterion_for_simple_filter = _build_criterion_for_simple_filter


def _is_hijri_date_field(doctype: str | None, field) -> bool:
	# Plain fieldnames only: a child table's filter arrives with the child's doctype and a plain name.
	if not doctype or not isinstance(field, str) or "." in field:
		return False
	df = frappe.get_meta(doctype).get_field(field)
	return bool(df and df.fieldtype == "Hijri Date")
