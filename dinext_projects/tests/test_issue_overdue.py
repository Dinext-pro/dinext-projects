import json
from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase


class TestIssueOverdue(TestCase):
	def test_scheduled_fixture_reads_sla_deadline_and_updates_overdue_flags(self):
		fixtures = Path(__file__).resolve().parents[1] / "fixtures" / "server_script.json"
		script, = [
			record["script"]
			for record in json.loads(fixtures.read_text(encoding="utf-8"))
			if record["name"] == "Issue_Is_Overdue_3"
		]
		now = datetime(2026, 12, 23, 12, 0)
		past_sla = datetime(2026, 12, 23, 11, 59)
		future_sla = datetime(2026, 12, 23, 12, 1)

		def issue(name, *, status="Open", manual=None, sla=None, overdue=False):
			return {
				"name": name,
				"status": status,
				"custom_expected_resolution_date": manual,
				"sla_resolution_by": sla,
				"custom_is_overdue": overdue,
			}

		issues = {
			row["name"]: row
			for row in (
				issue("manual", manual=date(2026, 12, 22)),
				issue("sla-only", sla=past_sla),
				issue("sla-before-manual", manual=date(2026, 12, 24), sla=past_sla),
				issue("future", manual=date(2026, 12, 24), sla=future_sla),
				issue("boundary", manual=now.date(), sla=now),
				issue("no-deadline", status="On Hold"),
				issue("closed", status="Closed", sla=past_sla, overdue=True),
				issue("resolved", status="Resolved", sla=past_sla, overdue=True),
				issue("already-marked", sla=past_sla, overdue=True),
			)
		}
		writes = {}

		def get_all(doctype, *, filters, fields):
			self.assertEqual((doctype, filters), ("Issue", {}))
			return [SimpleNamespace(**{field: row[field] for field in fields}) for row in issues.values()]

		def set_value(doctype, name, field, value):
			self.assertEqual((doctype, field), ("Issue", "custom_is_overdue"))
			self.assertNotIn(name, writes)
			writes[name] = value
			issues[name][field] = value

		frappe = SimpleNamespace(
			get_all=get_all,
			db=SimpleNamespace(set_value=set_value),
			utils=SimpleNamespace(now_datetime=lambda: now, get_datetime=lambda value: datetime.fromisoformat(str(value))),
		)
		program = compile(script, "Issue_Is_Overdue_3", "exec")
		exec(program, {"frappe": frappe})
		self.assertEqual(
			writes,
			{"manual": True, "sla-only": True, "sla-before-manual": True, "closed": False, "resolved": False},
		)

		writes.clear()
		exec(program, {"frappe": frappe})
		self.assertEqual(writes, {})
