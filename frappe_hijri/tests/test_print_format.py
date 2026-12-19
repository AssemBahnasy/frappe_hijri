"""Print formats, Jinja templates and report PDFs show Hijri dates in the Hijri Settings format.

Covers utils/formatters.py: patch_format_value.
"""

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import formatdate

from frappe_hijri.tests.utils import drop_hijri_doctype, make_hijri_doctype

TEST_DOCTYPE = "Test Hijri Print"
HIJRI_FIELD = {"fieldtype": "Hijri Date"}


class TestHijriPrintFormat(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		make_hijri_doctype(TEST_DOCTYPE, ["1448-07-09"])

	@classmethod
	def tearDownClass(cls):
		drop_hijri_doctype(TEST_DOCTYPE)
		super().tearDownClass()

	@IntegrationTestCase.change_settings("Hijri Settings", {"date_format": "dd/mm/yyyy"})
	def test_standard_print_format(self):
		name = frappe.get_all(TEST_DOCTYPE, pluck="name")[0]
		html = frappe.get_print(TEST_DOCTYPE, name)
		self.assertIn("09/07/1448", html)
		self.assertNotIn("1448-07-09", html)

	@IntegrationTestCase.change_settings("Hijri Settings", {"date_format": "dd/mm/yyyy"})
	def test_jinja_print_format(self):
		template = "{{ frappe.format_value(d, df) }} {{ frappe.format(d, df) }}"
		html = frappe.render_template(template, {"d": "1448-07-09", "df": HIJRI_FIELD})
		self.assertEqual(html, "09/07/1448 09/07/1448")

	@IntegrationTestCase.change_settings("Hijri Settings", {"date_format": "dd/mm/yyyy"})
	def test_python_callers(self):
		# Report PDFs call frappe.format (utils/print_format.py: download_report_pdf).
		self.assertEqual(frappe.format("1448-07-09", HIJRI_FIELD), "09/07/1448")
		self.assertEqual(frappe.format_value("1448-07-09", HIJRI_FIELD), "09/07/1448")
		self.assertEqual(frappe.format_value(None, HIJRI_FIELD), "")

	def test_unsaved_settings_use_the_doctype_default(self):
		frappe.db.savepoint("unsaved_settings")
		try:
			frappe.db.delete("Singles", {"doctype": "Hijri Settings", "field": "date_format"})
			frappe.db.value_cache.pop("Hijri Settings", None)
			self.assertEqual(frappe.format_value("1448-07-09", HIJRI_FIELD), "09-07-1448")
		finally:
			frappe.db.rollback(save_point="unsaved_settings")
			frappe.db.value_cache.pop("Hijri Settings", None)

	def test_other_fieldtypes_are_unchanged(self):
		self.assertEqual(frappe.format_value("2026-12-18", {"fieldtype": "Date"}), formatdate("2026-12-18"))
