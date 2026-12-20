"""Deadlines for the viewer's assigned, readable tasks and issues."""

import frappe
from frappe import _
from frappe.utils import add_days, cint, getdate

from dinext_projects.dashboard import CARDS, LISTS

DUE_FIELDS = {"Task": "exp_end_date", "Issue": "sla_resolution_by"}


def summarize(rows, today, days, limit):
	end = add_days(today, days)
	counts = {"overdue": 0, "today": 0, "upcoming": 0}
	upcoming = []
	for item in rows:
		due = item["due"]
		if not due or due > end:
			continue
		bucket = "overdue" if due < today else "today" if due == today else "upcoming"
		counts[bucket] += 1
		upcoming.append({**item, "bucket": bucket})
	upcoming.sort(key=lambda item: (item["due"], item["label"], item["name"]))
	return {"items": upcoming[:limit], "counts": counts, "days": days}


def assigned_work(source, *, read, readable_fields):
	for definition in LISTS:
		doctype = definition["document_type"]
		if doctype not in DUE_FIELDS or source not in ("all", doctype):
			continue
		if not frappe.has_permission(doctype, "read"):
			continue
		field = DUE_FIELDS[doctype]
		if not {"subject", field}.issubset(readable_fields(doctype)):
			continue
		# Match Dinext's Assigned to Me scope. Never expose private ToDo content.
		assignments = frappe.get_all(
			"ToDo",
			fields=["reference_name", "date"],
			filters={"allocated_to": frappe.session.user, "reference_type": doctype, "status": "Open"},
			order_by="date desc",
		)
		dates = {row.reference_name: getdate(row.date) for row in assignments if row.date}
		names = sorted({row.reference_name for row in assignments if row.reference_name})
		if not names:
			continue
		# Use the same open-work filters as the Projects Dashboard, before counting or limiting.
		filters = [*definition["list_filter"], [doctype, "name", "in", names]]
		for row in read(doctype, ["name", "subject", field], filters):
			due = dates.get(row.name) or (getdate(row[field]) if row.get(field) else None)
			if due and frappe.has_permission(doctype, "read", doc=row.name):
				yield {"doctype": doctype, "name": row.name, "label": row.subject or row.name, "due": due}


def deadlines(workspace, options):
	from dinext_common.dinext_dashboard.providers.access import HubAccess
	from dinext_common.portal.access import readable_fields
	from dinext_common.portal.cabinets.data import item_limit, read

	if frappe.session.user == "Guest" or not any(frappe.has_permission(dt, "read") for dt in DUE_FIELDS):
		return
	days = min(365, max(1, cint(options.get("days")) or 7))
	result = summarize(
		assigned_work(options.get("source") or "all", read=read, readable_fields=readable_fields),
		getdate(),
		days,
		item_limit(options, 3),
	)
	card = CARDS[0]
	if url := HubAccess().card_route(card["element_type"], card["target"]):
		result["link"] = {"label": _(card["label"]), "url": url}
	return result
