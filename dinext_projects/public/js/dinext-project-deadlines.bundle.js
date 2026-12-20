const { register, el, link } = dinext_common.dashboard.insights;

register("project_deadlines", (parent, { items, counts, days, link: more }) => {
	const line = el(parent, "div", "", "dx-line");
	for (const [field, title] of [
		["overdue", __("Overdue")], ["today", __("Today")], ["upcoming", __("Next {0} days", [days])],
	]) {
		const stat = el(line, "div");
		el(stat, "strong", counts[field], field === "overdue" && counts[field] ? "dx-negative" : "");
		el(stat, "div", title, "dx-meta");
	}
	if (!items.length) el(parent, "p", __("No deadlines in this period"), "dx-meta mt-3");
	for (const item of items) {
		const row = el(parent, "div", "", "dx-line");
		link(row, { label: item.label, parts: ["Form", item.doctype, item.name] });
		el(row, "span", frappe.datetime.str_to_user(item.due),
			item.bucket === "overdue" ? "dx-meta dx-negative" : "dx-meta");
	}
	if (more) link(el(parent, "div", "", "portal-cabinet-links"), more);
});
