# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.2.2 -> 14.0.1.3.0
#
# Changes: ``hr.employee.additional_job_ids`` changes from a plain field
#          into a stored compute field that unites the new
#          ``manual_additional_job_ids`` with the additional jobs of open
#          other duties assignments. The new manual relation starts
#          empty, so the next recompute would blank every existing
#          additional job. Copy the current relation rows into it first.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    """Copy ``additional_job_ids`` rows into the manual relation.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; inserts rows into the manual relation table
    """
    openupgrade.logged_query(
        env.cr,
        """
        INSERT INTO rel_employee_2_manual_additional_job
            (employee_id, job_id)
        SELECT employee_id, job_id
        FROM rel_employee_2_additional_job
        ON CONFLICT DO NOTHING
        """,
    )
    _logger.info("Copied additional jobs into the manual relation.")
