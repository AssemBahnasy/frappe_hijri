"""Throwaway DocTypes with a Hijri Date field, for tests."""

import frappe
from frappe.core.doctype.doctype.test_doctype import new_doctype


def make_hijri_doctype(doctype: str, hijri_dates: list[str], **kwargs) -> None:
	"""Create a DocType with one Hijri Date field, hijri_on, and one record per date; kwargs go to new_doctype."""
	drop_hijri_doctype(doctype)  # a leftover from an interrupted run
	new_doctype(
		doctype, fields=[{"fieldname": "hijri_on", "label": "Hijri On", "fieldtype": "Hijri Date"}], **kwargs
	).insert(ignore_permissions=True)
	for hijri_on in hijri_dates:
		frappe.get_doc({"doctype": doctype, "hijri_on": hijri_on}).insert()


def drop_hijri_doctype(doctype: str) -> None:
	# Creating a DocType commits (CREATE TABLE), so removing it must commit too, or the test's rollback
	# brings it back; Frappe keeps a deleted DocType's table, so its rows go first.
	if frappe.db.exists("DocType", doctype):
		frappe.db.delete(doctype)
		frappe.delete_doc("DocType", doctype, force=True)
		frappe.db.commit()
