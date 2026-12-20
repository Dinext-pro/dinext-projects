"""Default navigation and personal lists contributed to Dinext."""

CARDS = (
	{
		"section": "My Work",
		"element_type": "Workspace",
		"target": "Мои задачи",
		"label": "My Tasks",
		"description": (
			"Personal dashboard for your Issues and Tasks: assigned, overdue, and paused items, "
			"milestone quick lists, and shortcuts to create new requests."
		),
		"icon": "assign",
	},
	{
		"section": "Project Management",
		"element_type": "Workspace",
		"target": "Мои проекты",
		"label": "My Projects",
		"description": (
			"Portfolio overview, project directories, status breakdowns, workload and budget reports, "
			"and cost-center allocation links."
		),
		"icon": "project",
	},
	{
		"section": "Project Management",
		"element_type": "DocType",
		"target": "Project Portfolio",
		"label": "Project Portfolio",
		"description": "Groups related projects into portfolios for portfolio-level tracking and scoring.",
		"icon": "organization",
	},
)

SECTIONS = (
	{"section": "My Work", "list_limit": 5, "card_columns": 3},
	{"section": "Project Management", "list_limit": 8, "card_columns": 4},
)

LISTS = (
	{
		"section": "My Work",
		"document_type": "Issue",
		"show_quick_create": 1,
		"show_assigned": 1,
		"show_liked": 1,
		"show_attention": 1,
		"attention_filter": [
			["Issue", "status", "in", ["Open", "Replied", "On Hold"], False],
			["Issue", "custom_is_overdue", "=", 1, False],
		],
		"list_filter": [
			["Issue", "status", "in", ["Open", "Replied", "On Hold"], False],
		],
	},
	{
		"section": "My Work",
		"document_type": "Task",
		"show_quick_create": 1,
		"show_assigned": 1,
		"show_liked": 1,
		"show_attention": 1,
		"attention_filter": [
			["Task", "status", "=", "Overdue", False],
			["Task", "type", "!=", "Issue", False],
		],
		"list_filter": [
			["Task", "type", "!=", "Issue", False],
			["Task", "status", "not in", ["Completed", "Cancelled"], False],
		],
	},
	{
		"section": "Project Management",
		"document_type": "Project",
		"show_quick_create": 1,
		"show_assigned": 1,
		"show_liked": 0,
		"show_attention": 1,
		"attention_filter": [["Project", "workflow_state", "=", "На согласовании", False]],  # noqa: RUF001 - Literal workflow state
		"list_filter": [
			["Project", "status", "not in", ["Completed", "Cancelled"], False],
		],
	},
	{
		"section": "Project Management",
		"document_type": "Project Portfolio",
		"show_quick_create": 1,
		"show_assigned": 1,
		"show_liked": 0,
		"show_attention": 0,
		"attention_filter": [],
		"list_filter": [["Project Portfolio", "status", "=", "Активный", False]],
	},
)


def provide():
	result = {
		"priority": 10,
		"sources": {"Dinext": {"items": CARDS, "sections": SECTIONS, "lists": LISTS}},
	}
	# Existing installations can upgrade the domain apps before the portal.
	try:
		from dinext_common.portal.cabinets import registry
	except ModuleNotFoundError as exc:
		if exc.name not in {"dinext_common.portal", "dinext_common.portal.cabinets"}:
			raise
		return result
	if getattr(registry, "INSIGHTS_VERSION", 0) < 1:
		return result
	from frappe import _

	from dinext_projects.cabinet import status_choices

	result["types"] = {
		"project_deadlines": {
			"label": _("My Deadlines"),
			"category": _("Projects"),
			"app": "dinext_projects",
			"asset": "dinext-project-deadlines.bundle.js",
			"load": "dinext_projects.cabinet.deadlines",
			"fields": [
				registry.select(
					"source",
					"Work Items",
					(
						("all", "Tasks and Issues"),
						("Task", "Tasks"),
						("Issue", "Issues"),
					),
				),
				registry.field(
					"statuses",
					"Task and Issue Statuses",
					"MultiSelectPills",
					options=status_choices(),
					default=[],
					description=_("Leave empty to use the default statuses."),
				),
				registry.field("items", "Number of Records", "Int", default=3),
				registry.field("days", "Days Ahead", "Int", default=7),
			],
		},
	}
	result["patches"] = [
		{
			"page": registry.CABINET,
			"action": "add",
			"id": "cabinet-deadlines",
			"values": registry.tile(
				"cabinet-deadlines", "project_deadlines", 0, 12, 5, 8, title="My Deadlines"
			),
		}
	]
	return result
