"""Approval candidates from saved Project team memberships."""

import frappe
from frappe.utils import nowdate

ACTIVE_PROJECT_PARTICIPANTS = "Active Project Participants"


def recheck_project_participants(transition) -> bool:
	return (
		transition.get("custom_approver_source") == "Registered Source"
		and transition.get("custom_approver_provider") == ACTIVE_PROJECT_PARTICIPANTS
	)


def resolve_approvers(doc, _transition, source_type: str, *, for_update: bool = False) -> list[str]:
	if doc.doctype != "Project" or source_type != ACTIVE_PROJECT_PARTICIPANTS or not doc.name:
		return []

	team = frappe.qb.DocType("Project Team Details")
	user = frappe.qb.DocType("User")
	today = nowdate()
	query = (
		frappe.qb.from_(team)
		.join(user)
		.on(user.name == team.pt_participant)
		.select(user.name)
		.where(team.parent == doc.name)
		.where(team.parenttype == "Project")
		.where(team.parentfield == "custom_ts_details")
		.where(team.pt_participant_type.isnull() | team.pt_participant_type.isin(("", "User")))
		.where(team.pt_valid_from.isnull() | (team.pt_valid_from <= today))
		.where(team.pt_valid_for.isnull() | (team.pt_valid_for >= today))
		.where(user.enabled == 1)
	)
	if for_update:
		query = query.for_update()
	return sorted({name for (name,) in query.run()})
