"""Temporary assignments isolated to one cabinet Cypress run."""

import re

import frappe
from dinext_common.tests import portal_cabinet_ui
from frappe.utils import add_days, getdate


def seed():
	fixture = portal_cabinet_ui.seed()
	key = fixture["key"]
	try:
		owner = fixture["employee"]
		layer = "Custom DocPerm" if frappe.db.exists("Custom DocPerm", {"parent": "Task"}) else "DocPerm"
		frappe.get_doc(
			doctype=layer,
			parent="Task",
			parenttype="DocType",
			parentfield="permissions",
			role=f"Cabinet access {key}",
			permlevel=0,
			read=1,
			if_owner=1,
		).db_insert()
		frappe.clear_cache(doctype="Task")
		for suffix, offset in [("Late", -1), ("Today", 0), ("Next", 1), ("Unassigned", -2)]:
			name = f"Deadline {key} {suffix}"
			due = add_days(getdate(), offset)
			frappe.get_doc(
				doctype="Task",
				name=name,
				subject=name,
				owner=owner,
				type="Task",
				status="Open",
				exp_end_date=due,
			).db_insert()
			frappe.get_doc(
				doctype="DocShare",
				name=name,
				user=owner,
				share_doctype="Task",
				share_name=name,
				read=1,
			).db_insert()
			if suffix != "Unassigned":
				frappe.get_doc(
					doctype="ToDo",
					name=name,
					allocated_to=owner,
					status="Open",
					date=due,
					reference_type="Task",
					reference_name=name,
					description=name,
				).db_insert()
		frappe.clear_cache(user=owner)
		frappe.db.commit()
		return fixture
	except Exception:
		frappe.db.rollback()
		cleanup(key)
		raise


def cleanup(key):
	portal_cabinet_ui.guard()
	if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]{9}", key):
		raise ValueError("Invalid test run")
	for dt in ("DocShare", "ToDo", "Task"):
		frappe.db.delete(dt, {"name": ["like", f"Deadline {key} %"]})
	frappe.clear_cache(doctype="Task")
	return portal_cabinet_ui.cleanup(key)
