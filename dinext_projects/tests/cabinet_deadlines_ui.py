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
		for doctype in ("Task", "Issue"):
			layer = "Custom DocPerm" if frappe.db.exists("Custom DocPerm", {"parent": doctype}) else "DocPerm"
			frappe.get_doc(
				doctype=layer,
				parent=doctype,
				parenttype="DocType",
				parentfield="permissions",
				role=f"Cabinet access {key}",
				permlevel=0,
				read=1,
				if_owner=1,
			).db_insert()
		for doctype, suffix, offset, status in [
			("Task", "Late", -1, "Open"),
			("Task", "Today", 0, "Working"),
			("Task", "Next", 1, "Pending Review"),
			("Task", "Unassigned", -2, "Open"),
			("Issue", "Request", 3, "Replied"),
		]:
			name = f"Deadline {key} {suffix}"
			due = add_days(getdate(), offset)
			fields = {"type": "Task", "exp_end_date": due} if doctype == "Task" else {"sla_resolution_by": due}
			frappe.get_doc(
				doctype=doctype, name=name, subject=name, owner=owner, status=status, **fields
			).db_insert()
			frappe.get_doc(
				doctype="DocShare",
				name=name,
				user=owner,
				share_doctype=doctype,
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
					reference_type=doctype,
					reference_name=name,
					description=name,
				).db_insert()
		frappe.db.commit()
		for doctype in ("Task", "Issue"):
			frappe.clear_cache(doctype=doctype)
		frappe.clear_cache(user=owner)
		return fixture
	except Exception:
		frappe.db.rollback()
		cleanup(key)
		raise


def cleanup(key):
	portal_cabinet_ui.guard()
	if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]{9}", key):
		raise ValueError("Invalid test run")
	for dt in ("DocShare", "ToDo", "Task", "Issue"):
		frappe.db.delete(dt, {"name": ["like", f"Deadline {key} %"]})
	result = portal_cabinet_ui.cleanup(key)
	for doctype in ("Task", "Issue"):
		frappe.clear_cache(doctype=doctype)
	return result
