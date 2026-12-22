describe("Personal project deadlines", () => {
	let fixture;
	before(() => cy.task("deadlinesSeed", null, { log: false }).then((data) => { fixture = data; }));
	after(() => { if (fixture) cy.task("deadlinesCleanup", fixture.key); });

	it("filters assigned tasks and issues by the selected widget statuses", () => {
		const card = '[data-portal-widget="cabinet-deadlines"]';
		const statuses = '.modal.show .frappe-control[data-fieldname="provider_statuses"]';
		const edit = () => {
			cy.get("#page-Workspaces .dx-dashboard-menu:visible").click();
			cy.contains("#page-Workspaces .dropdown-item:visible", "Customize for Me").click();
			cy.get('[data-widget-id="cabinet-deadlines"]:visible button[title="Edit"]').click();
			cy.get('.modal.show input[data-fieldname="title"]').should("be.focused");
			cy.get(statuses).should("be.visible");
		};
		const save = () => {
			cy.contains(".modal.show button.btn-primary", "Apply").click();
			cy.contains(".dx-toolbar button", "Save").click();
			cy.get(".dx-toolbar").should("not.exist");
		};

		cy.login(fixture.employee, fixture.password);
		cy.openDesk("/app/my-cabinet");
		cy.get(card).should("contain.text", "Late");
		edit();
		for (const status of ["Working", "Replied"]) {
			cy.get(statuses).find("input:visible").clear().type(status);
			cy.get(statuses).contains(".awesomplete ul:visible li", status).should("be.visible");
			cy.get(statuses).find("input:visible").type("{enter}");
			cy.get(statuses).find(".tb-selected-value").contains(status).should("be.visible");
		}
		cy.get(statuses).find(".tb-selected-value").should("have.length", 2);
		save();
		cy.reload();
		const deadline = (name) => `Deadline ${fixture.key} ${name}`;
		cy.get(card).should("contain.text", deadline("Today")).and("contain.text", deadline("Request"))
			.and("not.contain.text", deadline("Late")).and("not.contain.text", deadline("Next"));
		cy.call("dinext_common.dinext_dashboard.api.get_dashboard", { workspace: "My Cabinet" })
			.its("body.message.widgets").then((widgets) => {
				const summary = widgets.find((item) => item.id === "cabinet-deadlines").data;
				expect(summary.counts).to.deep.equal({ overdue: 0, today: 1, upcoming: 1 });
				expect(summary.items.map((item) => item.doctype)).to.deep.equal(["Task", "Issue"]);
			});
		edit();
		for (let i = 0; i < 2; i++) {
			cy.get(statuses).find(".btn-remove").first().click();
		}
		save();
		cy.get(card).should("contain.text", "Late").and("contain.text", "Next");
	});

	it("prioritizes assigned deadlines and opens the selected task", () => {
		cy.login(fixture.employee, fixture.password);
		cy.openDesk("/app/my-cabinet");
		const card = '[data-portal-widget="cabinet-deadlines"]';
		cy.get(card).should("contain.text", "Late").and("contain.text", "Next")
			.and("not.contain.text", "Unassigned");
		cy.get(card).find("button").first().should("contain.text", "Late").click();
		cy.location("pathname").should("include", "/app/task/");
		cy.window().its("cur_frm.doc.name").should("eq", "Deadline " + fixture.key + " Late");
	});
});
