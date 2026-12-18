"""Timespan filters on Hijri Date fields count Hijri periods (utils/timespan.py)."""

import frappe
from frappe.tests import IntegrationTestCase
from hijridate import Hijri

from frappe_hijri.tests.utils import drop_hijri_doctype, make_hijri_doctype
from frappe_hijri.utils.timespan import get_hijri_timespan_range

# 18 Dec 2026 is 9 Rajab 1448 (month 7, so the quarter is months 7-9); 20 Jun 2026 is 5 Muharram 1448.
IN_RAJAB = "2026-12-18 12:00:00"
IN_MUHARRAM = "2026-06-20 12:00:00"


class TestHijriTimespanRange(IntegrationTestCase):
	def assert_ranges(self, today, expected):
		with self.freeze_time(today):
			for (operator, value), hijri_range in expected.items():
				self.assertEqual(get_hijri_timespan_range(operator, value), hijri_range, (operator, value))

	def test_months_quarters_and_years_are_hijri(self):
		self.assert_ranges(
			IN_RAJAB,
			{
				("Timespan", "this month"): ("1448-07-01", "1448-07-30"),
				("Timespan", "last month"): ("1448-06-01", "1448-06-29"),
				("Timespan", "this quarter"): ("1448-07-01", "1448-09-29"),
				("Timespan", "last quarter"): ("1448-04-01", "1448-06-29"),
				("Timespan", "last 6 months"): ("1448-01-01", "1448-06-29"),
				("Timespan", "next 6 months"): ("1448-10-01", "1449-03-30"),
				("Timespan", "this year"): ("1448-01-01", "1448-12-30"),
				("Timespan", "next year"): ("1449-01-01", "1449-12-29"),
				("previous", "1 month"): ("1448-06-01", "1448-06-29"),
				("next", "1 year"): ("1449-01-01", "1449-12-29"),
			},
		)

	def test_periods_cross_the_hijri_new_year(self):
		self.assert_ranges(
			IN_MUHARRAM,
			{
				("Timespan", "last month"): ("1447-12-01", "1447-12-29"),
				("Timespan", "last quarter"): ("1447-10-01", "1447-12-29"),
				("Timespan", "last year"): ("1447-01-01", "1447-12-29"),
			},
		)

	def test_days_are_the_same_days_in_hijri(self):
		self.assert_ranges(
			IN_RAJAB,
			{
				("Timespan", "today"): ("1448-07-09", "1448-07-09"),
				("Timespan", "yesterday"): ("1448-07-08", "1448-07-08"),
				("Timespan", "last 7 days"): ("1448-07-02", "1448-07-09"),
			},
		)

	def test_a_week_is_seven_days_around_today(self):
		with self.freeze_time(IN_RAJAB):
			first, last = get_hijri_timespan_range("Timespan", "this week")
		days = (Hijri.fromisoformat(last).to_gregorian() - Hijri.fromisoformat(first).to_gregorian()).days
		self.assertEqual(days, 6)
		self.assertTrue(first <= "1448-07-09" <= last)

	def test_an_unknown_period_gives_no_range(self):
		self.assertIsNone(get_hijri_timespan_range("Timespan", "someday"))


TEST_DOCTYPE = "Test Hijri Timespan"


class TestHijriTimespanFilter(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		make_hijri_doctype(TEST_DOCTYPE, ["1448-06-29", "1448-07-01", "1448-07-30", "1448-08-01"])

	@classmethod
	def tearDownClass(cls):
		drop_hijri_doctype(TEST_DOCTYPE)
		super().tearDownClass()

	def test_this_month_lists_the_hijri_month(self):
		with self.freeze_time(IN_RAJAB):
			found = frappe.get_list(
				TEST_DOCTYPE, filters=[["hijri_on", "Timespan", "this month"]], pluck="hijri_on"
			)
		self.assertEqual(sorted(found), ["1448-07-01", "1448-07-30"])
