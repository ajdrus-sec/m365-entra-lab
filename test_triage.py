import json
import unittest
from pathlib import Path

from triage import review


class SupportDesk(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).with_name("cases.json")
        self.rows = json.loads(path.read_text(encoding="utf-8"))

    def test_onboarding(self):
        self.assertEqual([review(r)[0] for r in self.rows[:3]],
                         ["LICENSE", "PENDING", "VERIFY"])

    def test_disabled_plan(self):
        self.assertEqual(review(self.rows[3])[0], "PLAN")

    def test_second_product(self):
        row = self.rows[4]
        row["user"]["licenseAssignmentStates"].reverse()
        self.assertEqual(review(row)[0], "VERIFY")

    def test_disabled_account(self):
        self.assertEqual(review(self.rows[5])[0], "IDENTITY")

    def test_missing_data(self):
        self.assertEqual(review(self.rows[6])[0], "UNKNOWN")

    def test_unrelated_error(self):
        row = self.rows[0]
        row["expectedSku"] = "suite-C"
        self.assertEqual(review(row)[0], "UNKNOWN")

    def test_direct_assignment(self):
        row = self.rows[0]
        row["user"]["licenseAssignmentStates"][0]["assignedByGroup"] = None
        self.assertIn("direct: CountViolation", review(row)[1])

    def test_unrelated_service(self):
        row = self.rows[2]
        row["licenseDetails"][0]["servicePlans"][0]["servicePlanName"] = "OTHER"
        self.assertEqual(review(row)[0], "UNKNOWN")
