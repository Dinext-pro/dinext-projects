"""Migrate the original Project manager rules before Workflow fixture import."""

from collections import defaultdict

import frappe

from dinext_projects.workflow_candidates import ACTIVE_PROJECT_PARTICIPANTS
from dinext_projects.workflow_settings import PROJECT_APPROVAL

MANAGER = "Dinext_Project_Manager"
INACTIVE_PROJECT = "doc.is_active == 'No'"
REVIEW = "На согласовании"  # noqa: RUF001
REJECT = "Не согласовано"  # noqa: RUF001
DEFAULT_TRANSITIONS = {
	("Черновик", "Передать на согласование", REVIEW, INACTIVE_PROJECT),
	("Отклонено", "Передать на согласование", REVIEW, INACTIVE_PROJECT),
	(REVIEW, REJECT, "Отклонено", INACTIVE_PROJECT),
	("Согласовано", "Редактировать", "Черновик", ""),
}


def execute():
	if not frappe.db.exists("Workflow", {"name": PROJECT_APPROVAL, "document_type": "Project"}):
		return

	workflow = frappe.get_doc("Workflow", PROJECT_APPROVAL, for_update=True)
	matches = defaultdict(list)
	for row in workflow.transitions:
		signature = (row.state, row.action, row.next_state, row.condition or "")
		if row.allowed == MANAGER and signature in DEFAULT_TRANSITIONS:
			matches[signature].append(row)

	for rows in matches.values():
		if len(rows) == 1 and rows[0].get("custom_approver_source") in (None, "", "Role"):
			frappe.db.set_value(
				"Workflow Transition",
				rows[0].name,
				{
					"custom_approver_source": "Registered Source",
					"custom_approver_provider": ACTIVE_PROJECT_PARTICIPANTS,
				},
				update_modified=False,
			)
	frappe.clear_document_cache("Workflow", PROJECT_APPROVAL)
