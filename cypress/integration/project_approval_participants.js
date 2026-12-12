const provider = "Active Project Participants";

describe("Project Approval candidate source", () => {
	it("offers the project team source on the four shipped manager transitions", () => {
		cy.login(Cypress.env("projectApprovalUser"), Cypress.env("projectApprovalPassword"));
		cy.openDesk("/app/workflow/Project%20Approval");
		cy.window().its("cur_frm.doc.name").should("eq", "Project Approval");
		cy.window().should((win) => expect(win.cur_frm.workflow_candidate_choices).to.exist);
		cy.window().then(async (win) => {
			const form = win.cur_frm;
			const choices = await form.workflow_candidate_choices;
			expect(choices.providers).to.include(provider);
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
			const row = managerRows[0];
			row.toggle_view(true);
			const control = row.grid_form.fields_dict.custom_approver_provider;
			expect(Array.from(control.$input[0].options, (option) => option.value)).to.include(provider);
			await control.set_value("");
			await control.set_value(provider);
			expect(row.doc.custom_approver_provider).to.equal(provider);
		});
	});
});
