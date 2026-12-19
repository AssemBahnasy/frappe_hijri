"""Every save checks Hijri Date fields and stores them as YYYY-MM-DD (utils/date_utils.py: validate_hijri_fields)."""

import frappe
from frappe.core.doctype.doctype.test_doctype import new_doctype
from frappe.tests import IntegrationTestCase, UnitTestCase

from frappe_hijri.tests.utils import drop_hijri_doctype, make_hijri_doctype
from frappe_hijri.utils.date_utils import validate_hijri_date

TEST_DOCTYPE = "Test Hijri Validation"
CHILD_DOCTYPE = "Test Hijri Validation Row"
PARENT_DOCTYPE = "Test Hijri Validation Parent"


class TestValidateHijriDate(UnitTestCase):
	def test_returns_the_stored_form(self):
		self.assertEqual(validate_hijri_date("1448-7-9"), "1448-07-09")
		self.assertEqual(validate_hijri_date(" 1448-07-30 "), "1448-07-30")
		self.assertIsNone(validate_hijri_date(None))

	def test_rejects_what_is_not_a_hijri_date(self):
		# Rajab 1448 has 30 days; 09-07-1448 is the display format, not the stored one.
		for value in (
			"1448-13-01",
			"1448-07-31",
			"1448-07-00",
			"1448-07-09-1",
			"09-07-1448",
			"1448/07/09",
			"x",
		):
			with self.subTest(value=value), self.assertRaises(frappe.ValidationError):
				validate_hijri_date(value)


class TestHijriFieldsOnSave(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		make_hijri_doctype(TEST_DOCTYPE, [])
		drop_hijri_doctype(PARENT_DOCTYPE)
		make_hijri_doctype(CHILD_DOCTYPE, [], istable=1)
		new_doctype(
			PARENT_DOCTYPE,
			fields=[{"fieldname": "rows", "label": "Rows", "fieldtype": "Table", "options": CHILD_DOCTYPE}],
		).insert(ignore_permissions=True)

	@classmethod
	def tearDownClass(cls):
		for doctype in (PARENT_DOCTYPE, CHILD_DOCTYPE, TEST_DOCTYPE):
			drop_hijri_doctype(doctype)
		super().tearDownClass()

	def test_an_invalid_date_is_refused(self):
		doc = frappe.get_doc({"doctype": TEST_DOCTYPE, "hijri_on": "1448-07-31"})
		self.assertRaises(frappe.ValidationError, doc.insert)

	def test_a_valid_date_is_stored_as_yyyy_mm_dd(self):
		doc = frappe.get_doc({"doctype": TEST_DOCTYPE, "hijri_on": "1448-7-9"}).insert()
		self.assertEqual(frappe.db.get_value(TEST_DOCTYPE, doc.name, "hijri_on"), "1448-07-09")

	def test_ignore_validate_still_checks(self):
		# Frappe checks its own field types even then (model/document.py: _validate).
		doc = frappe.get_doc({"doctype": TEST_DOCTYPE, "hijri_on": "1448-13-01"})
		doc.flags.ignore_validate = True
		self.assertRaises(frappe.ValidationError, doc.insert)

	def test_child_rows_are_checked(self):
		# Jumada al-Akhirah 1448 has 29 days.
		rows = [{"hijri_on": "1448-7-1"}, {"hijri_on": "1448-06-30"}]
		with self.assertRaisesRegex(frappe.ValidationError, "Row #2"):
			frappe.get_doc({"doctype": PARENT_DOCTYPE, "rows": rows}).insert()
		doc = frappe.get_doc({"doctype": PARENT_DOCTYPE, "rows": rows[:1]}).insert()
		self.assertEqual(doc.rows[0].hijri_on, "1448-07-01")
