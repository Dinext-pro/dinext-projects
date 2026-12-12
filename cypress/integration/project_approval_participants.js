const provider = "Active Project Participants";

describe("Project Approval candidate source", () => {
	it("offers the project team source on the four shipped manager transitions", () => {
		cy.login(Cypress.env("projectApprovalUser"), Cypress.env("projectApprovalPassword"));
		cy.openDesk("/app/workflow/Project%20Approval");
		cy.window().its("cur_frm.doc.name").should("eq", "Project Approval");
		cy.window().then(async (win) => {
			const form = win.cur_frm;
			await form.workflow_candidate_choices;
			const managerRows = form.fields_dict.transitions.grid.grid_rows.filter(
				(row) => row.doc.allowed === "Dinext_Project_Manager"
			);
			expect(managerRows.map((row) => row.doc.workflow_builder_id)).to.have.members([
				"action-1",
				"action-3",
				"action-5",
				"action-6",
			]);
			for (const { doc } of managerRows) {
				expect(doc.custom_approver_source).to.equal("Registered Source");
				expect(doc.custom_approver_provider).to.equal(provider);
			}
			managerRows[0].toggle_view(true);
		});
		cy.get(".grid-row-open [data-fieldname=custom_approver_provider] select")
			.select(provider)
			.should("have.value", provider);
	});
});
