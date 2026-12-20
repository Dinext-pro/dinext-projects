from datetime import date
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days

from dinext_projects import cabinet


class TestCabinetDeadlines(FrappeTestCase):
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
			patch("dinext_common.portal.access.readable_fields", return_value={"subject", "exp_end_date"}),
			patch("dinext_common.portal.cabinets.data.read", return_value=[frappe._dict(name="hidden")]),
		):
			self.assertEqual(list(cabinet.assigned_work("Task")), [])
			self.assertEqual(get.call_args.kwargs["filters"]["allocated_to"], frappe.session.user)
