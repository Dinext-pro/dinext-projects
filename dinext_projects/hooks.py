from dinext_projects.workflow_candidates import ACTIVE_PROJECT_PARTICIPANTS as _ACTIVE_PROJECT_PARTICIPANTS

app_name = "dinext_projects"
workflow_deadline_extensions = ["dinext_projects.workflow_deadlines.get_extensions"]
app_title = "Dinext Projects"
app_publisher = "Dinext"
app_description = "Dinext Projects"
app_email = "info@dinext.ru"
app_license = "GNU General Public License (v3)"

fixtures = [
    "Issue Identification Type",
    {
        "doctype": "Role Profile",
        "filters": [
            ["name", "in", 
            [
                "Финансы", 
                "Менеджер Проекта", 
                "Внутренний специалист", 
                "Внешний специалист", 
                "Sales-Менеджер"
            ]]
        ]
    },
    {
        "doctype": "Project Type",
        "filters": [
            ["name", "in", ["Внепроектные работы", "Коммерческий", "Внутренний", "Presale"]]
        ]
    },
    {
        "doctype": "Issue Priority",
        "filters": [
            ["name", "in", ["Низкий", "Средний", "Высокий"]]
        ]
    },
    {
        "doctype": "Custom HTML Block",
        "filters": [
            ["name", "in", ["Idea Picture", "DiLike Picture", "My Calendar", "Leaderboard"]]
        ]
    },
    {
        "doctype": "Issue Type",
        "filters": [
            ["name", "in", ["ЗНО", "ЗНИ", "Инцидент"]]
        ]
    },
    {
        "doctype": "Task Type",
        "filters": [
            ["name", "in", ["Issue", "Sprint", "Stage", "Phase"]]
        ]
    },
    {
        "doctype": "Custom Field",
        "filters": [
            ["module", "in", ["Dinext Projects"]]
        ]
    },
    {
        # Customize Form recreates field_order without module; keep it exported by name.
        "doctype": "Property Setter",
        "or_filters": [
            ["module", "in", ["Dinext Projects"]],
            ["name", "in", ["Project-main-field_order"]],
        ]
    },
    {
        "doctype": "Client Script",
        "filters": [
            ["module", "in", ["Dinext Projects"]],
        ]
    },
    {
        "doctype": "Server Script",
        "filters": [
            ["module", "in", ["Dinext Projects"]],
        ]
    },
    {
        "doctype": "Web Page",
        "filters": [
            ["module", "in", ["Dinext Projects"]],       
        ]
    },
    {
        "doctype": "Role",
        "filters": [
            ["name", "like", "%Dinext%"],
            ["name", "not in", [
                "Dinext_UT_Full_Access",
                "Dinext_UTP_Appoval",
                "Dinext_Financier",
                "Dinext_Fin_Dir",
                "Dinext_Budget_Approver",
            ]],
            ["disabled", "=", 0]
        ]
    },
    {
        "doctype": "Custom DocPerm",
        "filters": [
            ["role", "like", "%Dinext%"],
            ["parent", "not in", [
                "Timesheet Template",
                "User Timesheet",
                "User Timesheet Position",
                "User Timesheet Position Details",
                "Application For Leave",
                "Type Of Leave",
                "Working Hours Table",
                "Doctype For Timesheet",
                "User Projects",
                "Worker",
                "Working Hours On Date",
                "Project Payment Scheme",
                "Cost Level",
                "Rate Category",
                "Business Area",
                "Project Budget",
                "Expense Claim",
                "Expense Claim Type",
            ]],
        ]
    },
    {
        "doctype": "Workflow",
        "filters": [
            ["document_type", "in", ["Project"]],
            ["is_active", "=", 1],
        ]
    },
    {
        "doctype": "Workflow State",
        "filters": [
            ["workflow_state_name", "in", [
                "Черновик",
                "На согласовании",
                "Согласовано",
                "Отклонено",
            ]],
        ]
    },
    {
        "doctype": "Workflow Action Master",
        "filters": [
            ["workflow_action_name", "in", [
                "Передать на согласование",
                "Согласовано",
                "Не согласовано",
                "Редактировать",
            ]],
        ]
    },
    {
        "doctype": "DocType Permission",
        "filters": [
            ["ref_doctype", "in", [
                "ToDo",
                "Task",
                "Issue",
                "Meeting Notes",
            ]],
            ["docstatus", "!=", 2],
        ]
    }
]
''' '''


# Для выгрузки отчетов через fixtures - разблокировать строки ниже
#fixtures = [
#    {
#        "dt": "Report",
#        "filters": {"name": ("in", [
#                                    "Статус по всем ком.проектам",
#                                    "Мои задачи по датам",
#                                    "Контроль ставок по проектам",
#                                    "Контроль ставок по T&M проектам_V2",
#                                    "Контроль ставок по T&M проектам",
#                                   ])
#                   },
#    },
#]
# ------------------

# Apps
# ------------------

required_apps = ["dinext_common", "doctype_permission", "erpnext"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "dinext_projects",
# 		"logo": "/assets/dinext_projects/logo.png",
# 		"title": "Dinext Projects",
# 		"route": "/dinext_projects",
# 		"has_permission": "dinext_projects.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/dinext_projects/css/dinext_projects.css"
# app_include_js = "/assets/dinext_projects/js/dinext-desk.js"

# include js, css files in header of web template
# web_include_css = "/assets/dinext_projects/css/dinext_projects.css"
# web_include_js = "/assets/dinext_projects/js/dinext_projects.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "dinext_projects/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# Work Efforts UI → project_workload_assignment (ISS-2026-00002)
doctype_js = {
	"Project": "public/js/project_stakeholder_matrix.js",
}
doctype_list_js = {"Project": "public/js/project_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "dinext_projects/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "dinext_projects.utils.jinja_methods",
# 	"filters": "dinext_projects.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "dinext_projects.install.before_install"
after_install = "dinext_projects.install.after_install"
after_migrate = "dinext_projects.install.after_migrate"

# Uninstallation
# ------------

# before_uninstall = "dinext_projects.uninstall.before_uninstall"
# after_uninstall = "dinext_projects.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "dinext_projects.utils.before_app_install"
# after_app_install = "dinext_projects.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "dinext_projects.utils.before_app_uninstall"
# after_app_uninstall = "dinext_projects.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "dinext_projects.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Project": {
		"validate": "dinext_projects.project_approval.sync_draft_activation",
	},
	"Workflow": {
		"before_import": "dinext_projects.workflow_settings.preserve_project_approval_fixture",
	},
	"ToDo": {
		"on_update": "dinext_projects.issue_assignment.sync_issue_user_groups",
	},
}

application_for_leave_project_handlers = {
	"rebuild": "dinext_projects.application_for_leave.rebuild_user_projects",
	"validate_approval": "dinext_projects.application_for_leave.validate_approval_projects",
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"dinext_projects.tasks.all"
# 	],
# 	"daily": [
# 		"dinext_projects.tasks.daily"
# 	],
# 	"hourly": [
# 		"dinext_projects.tasks.hourly"
# 	],
# 	"weekly": [
# 		"dinext_projects.tasks.weekly"
# 	],
# 	"monthly": [
# 		"dinext_projects.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "dinext_projects.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "dinext_projects.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "dinext_projects.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["dinext_projects.utils.before_request"]
# after_request = ["dinext_projects.utils.after_request"]

# Job Events
# ----------
# before_job = ["dinext_projects.utils.before_job"]
# after_job = ["dinext_projects.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"dinext_projects.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

workflow_approval_email_profile_providers = ["dinext_projects.workflow_settings.email_profiles"]

workflow_approval_preserve_fixture_transition_ids = ['Project Approval']

workflow_approval_candidate_sources = {"Project": [_ACTIVE_PROJECT_PARTICIPANTS]}

workflow_approval_domain_handlers = {
	"Project": {
		"resolve_approvers": "dinext_projects.workflow_candidates.resolve_approvers",
		"recheck_transition_candidates": "dinext_projects.workflow_candidates.recheck_project_participants",
	},
}

dinext_dashboard_providers = ["dinext_projects.dashboard.provide"]
