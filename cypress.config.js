module.exports = {
	defaultCommandTimeout: 120000,
	pageLoadTimeout: 120000,
	requestTimeout: 180000,
	video: false,
	viewportHeight: 960,
	viewportWidth: 1400,
	retries: {
		runMode: 0,
		openMode: 0,
	},
	e2e: {
		setupNodeEvents(on, config) {
			const { execFileSync } = require("node:child_process");
			const path = require("node:path");
			const site = process.env.FRAPPE_SITE || "localhost";
			function execute(method, args) {
				const output = execFileSync("bench", ["--site", site, "execute", method, "--args", JSON.stringify(args)], {
					cwd: path.resolve(__dirname, "../.."), encoding: "utf8", timeout: 120000,
				});
				return JSON.parse(output.trim().split("\n").at(-1));
			}
			function fixture(method, ...args) {
				const url = execute("frappe.utils.get_site_url", [site]);
				if (new URL(url).origin !== new URL(config.baseUrl).origin) throw new Error("Test site mismatch");
				return execute(`dinext_projects.tests.cabinet_deadlines_ui.${method}`, args);
			}
			on("task", {
				deadlinesSeed: () => fixture("seed"),
				deadlinesCleanup: (key) => fixture("cleanup", key),
			});
		},
		baseUrl: "http://127.0.0.1:8000",
		specPattern: "cypress/integration/**/*.js",
		supportFile: "cypress/support/e2e.js",
		includeShadowDom: true,
		testIsolation: false,
	},
};
