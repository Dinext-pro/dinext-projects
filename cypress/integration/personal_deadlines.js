describe("Personal project deadlines", () => {
	let fixture;
	before(() => cy.task("deadlinesSeed", null, { log: false }).then((data) => { fixture = data; }));
	after(() => { if (fixture) cy.task("deadlinesCleanup", fixture.key); });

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
