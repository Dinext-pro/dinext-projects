from datetime import date
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days

from dinext_projects import cabinet, dashboard


class TestCabinetDeadlines(FrappeTestCase):
	def test_navigation_without_portal(self):
		with patch.object(frappe, "get_installed_apps", return_value=["dinext_common"]):
			provider = dashboard.provide()
		self.assertEqual(provider["sources"]["Dinext"]["items"], dashboard.CARDS)
		self.assertNotIn("patches", provider)

	def test_counts_are_computed_before_the_detail_limit(self):
		today = date(2026, 12, 5)
		rows = [
			{"name": str(i), "due": add_days(today, i), "label": "Assigned"} for i in (10, 2, 0, -3, 3, -2)
		]
		result = cabinet.summarize(rows, today, 3, 2)
		self.assertEqual(result["counts"], {"overdue": 2, "today": 1, "upcoming": 2})
		self.assertEqual([item["name"] for item in result["items"]], ["-3", "-2"])

	def test_assignee_is_the_session_user_and_denied_tasks_are_excluded(self):
		day = date(2026, 12, 5)
		with (
			patch.object(frappe, "has_permission", side_effect=lambda *a, **kw: kw.get("doc") != "hidden"),
			patch.object(
				frappe, "get_all", return_value=[frappe._dict(reference_name="hidden", date=day)]
			) as get,
		):
			items = cabinet.assigned_work(
				"Task",
				read=lambda *args: [frappe._dict(name="hidden")],
				readable_fields=lambda dt: {"subject", "exp_end_date"},
			)
			self.assertEqual(list(items), [])
			self.assertEqual(get.call_args.kwargs["filters"]["allocated_to"], frappe.session.user)

	def test_status_selection_uses_supported_values_and_keeps_other_filters(self):
		with (
			patch.object(frappe, "has_permission", return_value=True),
			patch.object(frappe, "get_all", return_value=[frappe._dict(reference_name="assigned")]) as assignments,
			patch.object(cabinet, "document_statuses", return_value=("Working", "Completed")),
		):
			def filters_for(statuses):
				queries = []
				list(cabinet.assigned_work(
					"Task",
					read=lambda doctype, fields, filters: queries.append(filters) or [],
					readable_fields=lambda dt: {"subject", "exp_end_date", "status"},
					statuses=statuses,
				))
				return queries

			filters = filters_for(["Working", "Completed", "Unknown"])[0]
			self.assertIn(["Task", "status", "in", ["Working", "Completed"]], filters)
			self.assertIn(["Task", "type", "!=", "Issue", False], filters)
			self.assertIn(["Task", "name", "in", ["assigned"]], filters)
			self.assertEqual(assignments.call_args.kwargs["filters"]["status"], "Open")
			self.assertEqual(filters_for(["Unknown"]), [])
			self.assertIn(["Task", "status", "not in", ["Completed", "Cancelled"], False], filters_for([])[0])
