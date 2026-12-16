# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class HrEmployeeBase(models.AbstractModel):
    """
    Adds other duties assignment traceability to the employee.

    Exposes the employee's ``employee_other_duties_assignment`` records
    and surfaces the extra job descriptions carried by whichever of
    those assignments are currently ``open``.
    """

    _inherit = "hr.employee.base"

    other_duties_assignment_ids = fields.One2many(
        string="Other Duties Assignments",
        comodel_name="employee_other_duties_assignment",
        inverse_name="employee_id",
        readonly=True,
    )
    extra_job_description_ids = fields.Many2many(
        string="Extra Job Description",
        comodel_name="job_description",
        compute="_compute_extra_job_description_ids",
        store=False,
        compute_sudo=True,
    )

    @api.depends(
        "other_duties_assignment_ids",
        "other_duties_assignment_ids.state",
    )
    def _compute_extra_job_description_ids(self):
        """Collect job descriptions from the employee's open assignments.

        Searches ``employee_other_duties_assignment`` for records that
        belong to this employee and are currently in the ``open`` state,
        then unions their ``job_description_ids``. Assignments still in
        ``draft``/``confirm`` or already ``done``/``terminate`` do not
        contribute.
        """
        EODA = self.env["employee_other_duties_assignment"]
        for record in self:
            criteria = [
                ("employee_id", "=", record.id),
                ("state", "=", "open"),
            ]
            result = EODA.search(criteria).mapped("job_description_ids")
            record.extra_job_description_ids = result


class HrEmployee(models.Model):
    """
    Combines manual and assignment-based additional job positions.

    ``additional_job_ids`` becomes the union of the manually entered
    ``manual_additional_job_ids`` and the additional jobs of the
    employee's open other duties assignments.
    """

    _inherit = "hr.employee"

    manual_additional_job_ids = fields.Many2many(
        string="Manual Additional Job Positions",
        comodel_name="hr.job",
        relation="rel_employee_2_manual_additional_job",
        column1="employee_id",
        column2="job_id",
        help="Additional job positions entered manually. They are "
        "combined with the additional job positions of open other "
        "duties assignments.",
    )
    additional_job_ids = fields.Many2many(
        compute="_compute_additional_job_ids",
        store=True,
        compute_sudo=True,
    )

    @api.depends(
        "manual_additional_job_ids",
        "other_duties_assignment_ids.state",
        "other_duties_assignment_ids.additional_job_id",
    )
    def _compute_additional_job_ids(self):
        """Combine manual jobs with the jobs of open assignments.

        The result is ``manual_additional_job_ids`` united with the
        ``additional_job_id`` of every ``open`` other duties assignment
        of the employee.
        """
        for record in self:
            result = record.manual_additional_job_ids
            open_assignments = record.other_duties_assignment_ids.filtered(
                lambda r: r.state == "open"
            )
            result |= open_assignments.mapped("additional_job_id")
            record.additional_job_ids = result

    @api.constrains("job_id")
    def _check_additional_job_assignment_open(self):
        """Reject a main job held through an open assignment.

        :raises ValidationError: when the condition method returns False
        """
        for employee in self.sudo():
            if not employee._check_additional_job_assignment_open_condition():
                error_message = (
                    _(
                        """
Context: Create or update an employee
Database ID: %s
Problem: The new main job is held as an additional job position
through an open other duties assignment
Solution: End that assignment first
"""
                    )
                    % (employee.id,)
                )
                raise ValidationError(error_message)

    def _check_additional_job_assignment_open_condition(self):
        """Tell whether the main job is free of open assignments.

        Extension point: override to relax or tighten the rule without
        touching the error message.

        :return: True when valid; never raises
        """
        self.ensure_one()
        if not self.job_id:
            return True
        open_assignments = self.other_duties_assignment_ids.filtered(
            lambda r: r.state == "open"
        )
        return self.job_id not in open_assignments.mapped("additional_job_id")
