"""Formats Hijri Date values in print formats, Jinja templates and report PDFs (docs/python/server-utils.md).

Wraps frappe.utils.formatters.format_value, as its "Date" branch formats Gregorian dates.
"""

import sys

_patched = False


def patch_format_value():
	"""Format "Hijri Date" fields with the Hijri Settings format, once per process."""
	global _patched
	if _patched:
		return
	_patched = True

	import frappe.utils.formatters as _fmt_mod

	_original = _fmt_mod.format_value

	def _hijri_aware_format_value(value, df=None, doc=None, currency=None, translated=False, format=None):
		if df and df.get("fieldtype") == "Hijri Date" and value:
			from frappe_hijri.utils.date_utils import format_hijri_date

			return format_hijri_date(value)

		return _original(
			value,
			df=df,
			doc=doc,
			currency=currency,
			translated=translated,
			format=format,
		)

	_fmt_mod.format_value = _hijri_aware_format_value
	# frappe.format_value, its alias frappe.format and other early imports still hold the original.
	for module in list(sys.modules.values()):
		names = getattr(module, "__dict__", None) or {}
		for name in ("format_value", "format"):
			if names.get(name) is _original:
				setattr(module, name, _hijri_aware_format_value)
