# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging

_logger = logging.getLogger(__name__)


def post_init_hook(cr, registry):
    """Copy existing additional jobs into the manual companion field.

    ``hr.employee.additional_job_ids`` becomes a stored compute field
    in this module, whose manual input lives in
    ``manual_additional_job_ids``. On a database where
    ``ssi_hr_employee`` already holds data, the manual relation starts
    empty and the next recompute would blank every existing additional
    job. Copy the current relation rows first.

    :param cr: the database cursor
    :param registry: the module registry (unused)
    :return: nothing; inserts rows into the manual relation table
    """
    cr.execute(
        """
        INSERT INTO rel_employee_2_manual_additional_job
            (employee_id, job_id)
        SELECT employee_id, job_id
        FROM rel_employee_2_additional_job
        ON CONFLICT DO NOTHING
        """
    )
    _logger.info(
        "Copied %s additional job row(s) into the manual relation.", cr.rowcount
    )
