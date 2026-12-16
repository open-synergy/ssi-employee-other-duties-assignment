# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

from odoo.addons.ssi_employee_other_duties_assignment.hooks import post_init_hook

MODULE = "ssi_employee_other_duties_assignment"
RELATION_OLD = "rel_employee_2_additional_job"
RELATION_MANUAL = "rel_employee_2_manual_additional_job"


@tagged("post_install", "-at_install")
class TestEmployeeOtherDutiesAssignmentAdditionalJob(YamlTransactionCase):
    """Cover additional job positions held through other duties.

    Scenarios in YAML check the combination of manual and
    assignment-based additional jobs, the required job on flagged
    types, and the rejection of a main job change into a job held
    through an open assignment. Pure Python methods cover the data
    copy done by ``post_init_hook`` and the post-migration script.
    """

    def _plant_additional_job(self):
        """Plant one additional job row and clear the manual relation.

        :return: tuple ``(employee, job)`` of the planted pair
        """
        employee = self.env["hr.employee"].create({"name": "EODA Planted Employee"})
        job = self.env["hr.job"].create({"name": "EODA Planted Job"})
        cr = self.env.cr
        cr.execute(f"DELETE FROM {RELATION_MANUAL}")  # nosec
        cr.execute(
            f"INSERT INTO {RELATION_OLD} (employee_id, job_id) VALUES (%s, %s)",
            (employee.id, job.id),
        )
        return employee, job

    def _manual_rows(self, employee):
        """Read the manual relation rows of an employee.

        :param employee: the ``hr.employee`` record
        :return: list of job ids in the manual relation
        """
        self.env.cr.execute(
            f"SELECT job_id FROM {RELATION_MANUAL} WHERE employee_id = %s",  # nosec
            (employee.id,),
        )
        return [row[0] for row in self.env.cr.fetchall()]

    def test_employee_other_duties_assignment_additional_job(self):
        """Run the additional job scenario suite."""
        self.run_yaml_scenario(
            "test_data_employee_other_duties_assignment_additional_job.yaml"
        )

    def test_post_init_hook_copies_additional_jobs(self):
        """Assert the install hook copies rows into the manual relation.

        Pure Python - trigger P10 (L-11: the hook must be called with
        planted relation rows, which a YAML step cannot plant) and P1
        (L-01: SQL rows are read back).
        """
        employee, job = self._plant_additional_job()
        post_init_hook(self.env.cr, self.env.registry)
        self.assertEqual(self._manual_rows(employee), [job.id])
        post_init_hook(self.env.cr, self.env.registry)
        self.assertEqual(self._manual_rows(employee), [job.id])

    def test_post_migration_copies_additional_jobs(self):
        """Assert the post-migration copies rows into the manual relation.

        Pure Python - trigger P10 (L-11: the script must be imported
        from its file, which ``EVAL:`` cannot do) and P1 (L-01: SQL
        rows are read back).
        """
        employee, job = self._plant_additional_job()
        path = os.path.join(
            get_module_path(MODULE), "migrations", "14.0.1.3.0", "post-migration.py"
        )
        spec = importlib.util.spec_from_file_location("post_migrate_1_3_0", path)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        for _run in range(2):
            script.migrate(self.env.cr, "14.0.1.2.2")
            self.assertEqual(self._manual_rows(employee), [job.id])
