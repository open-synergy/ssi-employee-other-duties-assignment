# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. 14.0 HttpCase has no cls.env in
# setUpClass; only HttpSavepointCase does.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiHrEmployee(HttpSavepointCase):
    """Tour tests for the ``hr.employee`` extension work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the employee and job position the tour works with."""
        super().setUpClass()
        cls.employee = cls.env["hr.employee"].create({"name": "TOUR-EODA-EMPLOYEE"})
        cls.job = cls.env["hr.job"].create({"name": "TOUR-EODA-JOB"})

    def test_edit(self):
        """Run the edit tour for the ``hr.employee`` extension.

        IK: docs/hr_employee/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_employee_other_duties_assignment_hr_employee_edit",
            login="admin",
        )
