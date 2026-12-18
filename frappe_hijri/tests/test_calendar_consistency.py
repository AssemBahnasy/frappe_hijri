"""The browser and the server must agree on every Hijri date.

Runs the desk's converter (public/js/utils/hijri_utils.js) in Node with the boot info the
server sends, and compares its answers with the server's endpoints (api/hijri.py) and
validator (utils/date_utils.py).
"""

import json
import shutil
import subprocess
from datetime import date, timedelta

import frappe
from frappe.tests import IntegrationTestCase
from hijridate import Hijri, ummalqura

from frappe_hijri.api.hijri import get_hijri_month_length, gregorian_to_hijri, hijri_to_gregorian
from frappe_hijri.boot import extend_bootinfo
from frappe_hijri.utils.date_utils import _month_length

# Loads hijri_utils.js as the desk does (a script setting window.frappe_hijri), then
# answers every question in the input at once.
NODE_RUNNER = """
const fs = require("fs");
const vm = require("vm");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const context = {
	frappe: { boot: input.boot, datetime: { nowdate: () => input.nowdate } },
};
context.window = context;
vm.createContext(context);
vm.runInContext(fs.readFileSync(input.source, "utf8"), context);
const h = context.frappe_hijri.hijri;
const ymd = (r) => [r.year, r.month, r.day];
process.stdout.write(JSON.stringify({
	to_hijri: input.gregorian.map(([y, m, d]) => ymd(h.gregorianToHijri(y, m, d))),
	to_gregorian: input.hijri.map(([y, m, d]) => ymd(h.hijriToGregorian(y, m, d))),
	month_days: input.months.map(([y, m]) => h.hijriMonthDays(y, m)),
	today: input.nowdate ? ymd(h.today()) : null,
}));
"""

# Before and after the Umm al-Qura table (1924-08-01 to 2077-11-16), where both sides
# fall back to the tabular calendar.
GREGORIAN_OUTSIDE_TABLE = [
	date(700, 3, 1),
	date(1800, 6, 15),
	date(1900, 1, 1),
	date(1924, 7, 31),
	date(2077, 11, 17),
	date(2100, 1, 1),
]
HIJRI_YEARS_OUTSIDE_TABLE = [1300, 1342, 1501, 1600]


def as_tuple(result):
	return (result["year"], result["month"], result["day"])


class TestCalendarConsistency(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.boot = frappe._dict()
		extend_bootinfo(cls.boot)

	def run_browser_converter(self, gregorian=(), hijri=(), months=(), nowdate=None):
		node = shutil.which("node")
		if not node:
			self.skipTest("Node.js is needed to run the desk's converter")

		payload = {
			"source": frappe.get_app_path("frappe_hijri", "public", "js", "utils", "hijri_utils.js"),
			"boot": {"hijri_umm_al_qura": self.boot.hijri_umm_al_qura},
			"gregorian": [list(d) for d in gregorian],
			"hijri": [list(d) for d in hijri],
			"months": [list(m) for m in months],
			"nowdate": nowdate,
		}
		result = subprocess.run(
			[node, "-e", NODE_RUNNER],
			input=json.dumps(payload),
			capture_output=True,
			text=True,
			check=False,
		)
		self.assertEqual(result.returncode, 0, result.stderr)
		return json.loads(result.stdout)

	def assert_same(self, questions, browser, server):
		mismatches = [
			(q, tuple(b) if isinstance(b, list) else b, s)
			for q, b, s in zip(questions, browser, server, strict=True)
			if (tuple(b) if isinstance(b, list) else b) != s
		]
		self.assertFalse(
			mismatches,
			f"{len(mismatches)} answers differ, first (question, browser, server): {mismatches[:5]}",
		)

	def test_boot_sends_the_server_table(self):
		table = self.boot.hijri_umm_al_qura
		self.assertEqual(table["month_offset"], ummalqura.HIJRI_OFFSET)
		self.assertEqual(tuple(table["month_starts"]), ummalqura.MONTH_STARTS)

	def test_gregorian_to_hijri_matches_server(self):
		first, last = (date(*d) for d in ummalqura.GREGORIAN_RANGE)
		days = [first + timedelta(days=n) for n in range((last - first).days + 1)]
		days += GREGORIAN_OUTSIDE_TABLE
		questions = [(d.year, d.month, d.day) for d in days]

		browser = self.run_browser_converter(gregorian=questions)["to_hijri"]
		server = [as_tuple(gregorian_to_hijri(d.isoformat())) for d in days]

		self.assert_same(questions, browser, server)

	def test_hijri_to_gregorian_matches_server(self):
		(first_year, *_), (last_year, *_) = ummalqura.HIJRI_RANGE
		months = [(y, m) for y in range(first_year, last_year + 1) for m in range(1, 13)]
		lengths = [get_hijri_month_length(y, m) for y, m in months]
		questions = [(y, m, 1) for y, m in months]
		questions += [(y, m, length) for (y, m), length in zip(months, lengths, strict=True)]

		answers = self.run_browser_converter(hijri=questions, months=months)
		server = [as_tuple(hijri_to_gregorian(y, m, d)) for y, m, d in questions]

		self.assert_same(questions, answers["to_gregorian"], server)
		self.assert_same(months, answers["month_days"], lengths)

	def test_today_follows_frappe_not_the_computer_clock(self):
		# A "today" far from the real one: reading the computer's clock would give another day.
		nowdate = "2030-01-15"

		browser = self.run_browser_converter(nowdate=nowdate)["today"]

		self.assertEqual(tuple(browser), as_tuple(gregorian_to_hijri(nowdate)))

	def test_strings_and_day_past_month_end_match_server(self):
		# Day 30 of every 29-day month is clamped to the 29th on both sides; numbers may
		# arrive as strings (form values, URL parts).
		(first_year, *_), (last_year, *_) = ummalqura.HIJRI_RANGE
		short_months = [
			(y, m)
			for y in range(first_year, last_year + 1)
			for m in range(1, 13)
			if get_hijri_month_length(y, m) == 29
		]
		questions = [(str(y), str(m), "30") for y, m in short_months]

		browser = self.run_browser_converter(hijri=questions)["to_gregorian"]
		server = [as_tuple(hijri_to_gregorian(y, m, d)) for y, m, d in questions]

		self.assert_same(questions, browser, server)

	def test_fallback_month_names_match_library(self):
		# Outside the table the server converts itself; its names must be the library's.
		for day in GREGORIAN_OUTSIDE_TABLE:
			result = gregorian_to_hijri(day.isoformat())
			in_table = Hijri(1446, result["month"], 1)
			self.assertEqual(result["month_name"], in_table.month_name(), day)
			self.assertEqual(result["month_name_ar"], in_table.month_name("ar"), day)

	def test_month_length_outside_table_matches_validator(self):
		months = [(y, m) for y in HIJRI_YEARS_OUTSIDE_TABLE for m in range(1, 13)]

		browser = self.run_browser_converter(months=months)["month_days"]
		server = [_month_length(y, m) for y, m in months]

		self.assert_same(months, browser, server)
