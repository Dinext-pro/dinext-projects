import json
from pathlib import Path
from unittest.mock import patch

import frappe
from dinext_common.workflow_approval import api, engine
from dinext_common.workflow_approval.permissions import workflow_source_user
from frappe.modules.import_file import import_doc
from frappe.share import add_docshare
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, nowdate

from dinext_projects.patches.v1_0.enable_active_project_participants import MANAGER, REJECT, REVIEW, execute
from dinext_projects.workflow_candidates import ACTIVE_PROJECT_PARTICIPANTS, resolve_approvers
from dinext_projects.workflow_settings import PROJECT_APPROVAL

DIRECTOR = "Dinext_Projects_Director"
SOURCE = "Registered Source"
SUBMIT = "Передать на согласование"
DRAFT = "Черновик"
REJECTED = "Отклонено"
APPROVED = "Согласовано"


def _shipped_workflow():
	path = Path(frappe.get_app_path("dinext_projects", "fixtures", "workflow.json"))
	return next(
		workflow
		for workflow in json.loads(path.read_text(encoding="utf-8"))
		if workflow["name"] == PROJECT_APPROVAL
	)


def _manager_rows(workflow):
	return {row.workflow_builder_id: row for row in workflow.transitions if row.allowed == MANAGER}


class TestProjectApprovalParticipants(FrappeTestCase):
	def setUp(self):
		self.addCleanup(frappe.set_user, frappe.session.user)
		frappe.set_user("Administrator")
		for flag in ("mute_emails", "suppress_workflow_mail"):
			self.addCleanup(setattr, frappe.flags, flag, frappe.flags.get(flag))
			setattr(frappe.flags, flag, True)
		frappe.db.savepoint("project_approval_participants")
		self.addCleanup(frappe.clear_cache, doctype="Workflow")
		self.addCleanup(frappe.db.rollback, save_point="project_approval_participants")

	def _user(self, role=None, *, enabled=True):
		return (
			frappe.get_doc(
				{
					"doctype": "User",
					"email": f"project-approval-{frappe.generate_hash(length=10)}@example.test",
					"first_name": "Project Approval Test",
					"send_welcome_email": 0,
					"user_type": "System User",
					"enabled": enabled,
					"roles": [{"role": role}] if role else [],
				}
			)
			.insert(ignore_permissions=True)
			.name
		)

	def _worker(self, user):
		worker = frappe.db.get_value("Worker", {"wuser": user}, "name")
		if worker:
			return worker
		doc = frappe.get_doc(
			{
				"doctype": "Worker",
				"name": f"Project approval {frappe.generate_hash(length=10)}",
				"wuser": user,
				"wvalid_from": nowdate(),
				"wtype": "Employee",
			}
		)
		doc.db_insert()
		return doc.name

	def _project(self, *members):
		label = f"Project approval test {frappe.generate_hash(length=10)}"
		role = frappe.get_doc({"doctype": "Project Role", "role_name": label, "enabled": 1}).insert()
		use_workers = frappe.get_meta("Project Team Details").has_field("pt_worker")
		team = []
		for member in members:
			row = {"pt_role": role.name, "pt_participant_type": "User", **member}
			if use_workers:
				row["pt_worker"] = self._worker(row["pt_participant"])
			team.append(row)
		return frappe.get_doc(
			{
				"doctype": "Project",
				"name": label,
				"project_name": label,
				"company": frappe.db.get_value("Company", {}, "name"),
				"project_type": "Внутренний",
				"custom_payment_scheme": frappe.db.get_value("Project Payment Scheme", {}, "name"),
				"is_active": "No",
				"custom_ts_details": team,
			}
		).insert(ignore_permissions=True)

	def _options(self, project, user):
		with workflow_source_user(user):
			return api.get_transitions({"doctype": "Project", "name": project.name})

	def _apply(self, project, user, option):
		with workflow_source_user(user):
			return api.apply_workflow(
				{"doctype": "Project", "name": project.name},
				option["action"],
				transition_uuid=option["custom_transition_uuid"],
				task_name=option["task_name"],
			)

	def _act(self, project, user, action):
		options = [option for option in self._options(project, user) if option["action"] == action]
		self.assertEqual(len(options), 1)
		self._apply(project, user, options[0])
		return options[0]["task_name"]

	def test_saved_periods_enabled_users_and_unique_assignments(self):
		today = nowdate()
		yesterday, tomorrow = add_days(today, -1), add_days(today, 1)
		boundary, start_only, end_only, future, expired = (self._user(MANAGER) for _ in range(5))
		disabled = self._user(MANAGER, enabled=False)
		without_role = self._user()
		project = self._project(
			{"pt_participant": boundary, "pt_valid_from": today, "pt_valid_for": today},
			{"pt_participant": boundary, "pt_valid_from": yesterday},
			{"pt_participant": start_only, "pt_valid_from": today},
			{"pt_participant": end_only, "pt_valid_for": today},
			{"pt_participant": future, "pt_valid_from": tomorrow},
			{"pt_participant": expired, "pt_valid_for": yesterday},
			{"pt_participant": disabled},
			{"pt_participant": without_role},
		)
		self.assertEqual(
			resolve_approvers(project, None, ACTIVE_PROJECT_PARTICIPANTS),
			sorted((boundary, start_only, end_only, without_role)),
		)
		self.assertEqual(
			sorted(
				frappe.get_all(
					"Workflow Task",
					filters={"reference_name": project.name, "status": "Working"},
					pluck="approver",
				)
			),
			sorted((boundary, start_only, end_only)),
		)
		self.assertEqual(self._options(self._project(), boundary), [])

	def test_document_permission_and_transition_condition_are_required(self):
		manager = self._user(MANAGER)
		allowed_project = self._project({"pt_participant": manager})
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": manager,
				"allow": "Project",
				"for_value": allowed_project.name,
			}
		).insert()
		restricted_project = self._project({"pt_participant": manager})
		self.assertFalse(engine._has_source_read_permission(restricted_project, manager))
		self.assertFalse(
			frappe.db.exists(
				"Workflow Task", {"reference_name": restricted_project.name, "approver": manager}
			)
		)
		transition = _manager_rows(frappe.get_doc("Workflow", PROJECT_APPROVAL))["action-1"]
		transition.condition = "False"
		self.assertIsNone(engine._eligible_approvers(allowed_project, transition))

	def test_manager_actions_use_the_team_in_every_state(self):
		manager, outsider = self._user(MANAGER), self._user(MANAGER)
		director = self._user(DIRECTOR)
		project = self._project({"pt_participant": manager})
		add_docshare("Project", project.name, user=director, write=1)
		for user, action, state in (
			(manager, SUBMIT, REVIEW),
			(manager, REJECT, REJECTED),
			(manager, SUBMIT, REVIEW),
			(director, APPROVED, APPROVED),
			(manager, "Редактировать", DRAFT),
		):
			with self.subTest(action=action, state=state):
				self.assertEqual(self._options(project, outsider), [])
				self._act(project, user, action)
				self.assertEqual(frappe.db.get_value("Project", project.name, "workflow_state"), state)

	def test_workflow_action_checks_membership_again(self):
		manager = self._user(MANAGER)
		today = nowdate()
		for change in ("expired", "removed"):
			with self.subTest(change=change):
				project = self._project({"pt_participant": manager, "pt_valid_for": today})
				(option,) = self._options(project, manager)
				current_date = today
				if change == "expired":
					current_date = add_days(today, 1)
				else:
					frappe.db.delete("Project Team Details", {"name": project.custom_ts_details[0].name})
				with patch("dinext_projects.workflow_candidates.nowdate", return_value=current_date):
					self.assertEqual(self._options(project, manager), [])
					with self.assertRaises(frappe.PermissionError):
						self._apply(project, manager, option)
				self.assertEqual(frappe.db.get_value("Project", project.name, "workflow_state"), DRAFT)

	def test_shipped_rules_and_client_sources_survive_fixture_import(self):
		shipped = _shipped_workflow()
		self.assertEqual(
			len(
				[
					row
					for row in shipped["transitions"]
					if row.get("custom_approver_provider") == ACTIVE_PROJECT_PARTICIPANTS
				]
			),
			4,
		)
		workflow = frappe.get_doc("Workflow", PROJECT_APPROVAL)
		rows = _manager_rows(workflow)
		self.assertEqual(set(rows), {"action-1", "action-3", "action-5", "action-6"})
		self.assertEqual(
			{row.custom_approver_provider for row in rows.values()}, {ACTIVE_PROJECT_PARTICIPANTS}
		)
		group = frappe.get_doc(
			{
				"doctype": "User Group",
				"name": f"Project approval {frappe.generate_hash(length=10)}",
				"user_group_members": [{"user": self._user()}],
			}
		).insert()
		for row in rows.values():
			frappe.db.set_value(
				"Workflow Transition",
				row.name,
				{"custom_approver_source": "Role", "custom_approver_provider": None},
			)
		frappe.db.set_value(
			"Workflow Transition",
			rows["action-3"].name,
			{"custom_approver_source": "User Group", "custom_approver_group": group.name},
		)
		frappe.db.set_value(
			"Workflow Transition", rows["action-6"].name, "condition", "doc.is_active == 'Yes'"
		)
		execute()
		with patch.dict(frappe.flags, {"in_fixtures": True, "in_import": False}):
			import_doc(shipped, data_import=True)
		modified = _manager_rows(frappe.get_doc("Workflow", PROJECT_APPROVAL))
		for key, row in modified.items():
			self.assertEqual(
				(row.name, row.custom_transition_uuid), (rows[key].name, rows[key].custom_transition_uuid)
			)
		self.assertEqual(modified["action-3"].custom_approver_source, "User Group")
		self.assertEqual(modified["action-3"].custom_approver_group, group.name)
		self.assertEqual(modified["action-6"].custom_approver_source, "Role")
		for key in ("action-1", "action-5"):
			self.assertEqual(
				(modified[key].custom_approver_source, modified[key].custom_approver_provider),
				(SOURCE, ACTIVE_PROJECT_PARTICIPANTS),
			)
		frappe.db.set_value(
			"Workflow Transition", modified["action-1"].name, "custom_approver_source", "Role"
		)
		with patch.dict(frappe.flags, {"in_fixtures": True, "in_import": False}):
			import_doc(_shipped_workflow(), data_import=True)
		self.assertEqual(
			frappe.db.get_value("Workflow Transition", modified["action-1"].name, "custom_approver_source"),
			"Role",
		)

	def test_rebuild_keeps_old_history_and_carries_compatible_votes(self):
		manager, second_manager, outsider = (self._user(MANAGER) for _ in range(3))
		director = self._user(DIRECTOR)
		second_director = self._user(DIRECTOR)
		workflow = frappe.get_doc("Workflow", PROJECT_APPROVAL)
		reject = _manager_rows(workflow)["action-3"]
		approve = next(row for row in workflow.transitions if row.action == APPROVED)
		minimum = {"custom_parallel_approval_policy": "Minimum", "custom_minimum_approvals": 2}
		frappe.db.set_value("Workflow Transition", reject.name, {**minimum, "custom_approver_source": "Role"})
		frappe.db.set_value("Workflow Transition", approve.name, minimum)
		frappe.clear_cache(doctype="Workflow")
		project = self._project({"pt_participant": manager}, {"pt_participant": second_manager})
		for reviewer in (director, second_director):
			add_docshare("Project", project.name, user=reviewer, write=1)
		self._act(project, manager, SUBMIT)
		old_director_task = self._act(project, director, APPROVED)
		old_manager_task = self._act(project, outsider, REJECT)
		old_task = frappe.get_doc("Workflow Task", old_manager_task)
		execute()
		self.assertTrue(engine.preview_configuration_conflict(old_task))
		result = api.reset_round(old_task.approval_round_id, "Project active participant migration test")
		self.assertEqual(frappe.db.get_value("Workflow Task", old_manager_task, "status"), "Completed")
		self.assertTrue(
			frappe.db.exists(
				"Workflow Task",
				{
					"name": ("in", result["new_tasks"]),
					"reused_from_workflow_task": old_director_task,
					"completion_source": "Carried",
				},
			)
		)
		self.assertEqual(self._options(project, outsider), [])
		self.assertTrue(any(option["action"] == REJECT for option in self._options(project, manager)))
