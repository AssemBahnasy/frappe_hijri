"""The apps screen entry is for desk users: a website user would be sent to the desk after
signing in (hooks.py: add_to_apps_screen)."""

import frappe
from frappe.apps import get_apps
from frappe.tests import IntegrationTestCase

WEBSITE_USER = "_test_hijri_website@example.com"


class TestAppsScreen(IntegrationTestCase):
	def test_a_website_user_is_not_offered_the_app(self):
		if not frappe.db.exists("User", WEBSITE_USER):
			frappe.get_doc(
				{
					"doctype": "User",
					"email": WEBSITE_USER,
					"first_name": "Visitor",
					"user_type": "Website User",
					"send_welcome_email": 0,
				}
			).insert(ignore_permissions=True)
		frappe.set_user(WEBSITE_USER)
		self.addCleanup(frappe.set_user, "Administrator")
		self.assertNotIn("frappe_hijri", [app["name"] for app in get_apps()])
