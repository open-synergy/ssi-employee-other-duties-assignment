# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class EmployeeOtherDutiesAssignment(models.Model):
    """
    Record an additional duty assignment given to an employee, on top of
    the employee's regular job position.

    Tracks the assignment through the standard transaction lifecycle
    (draft, confirm, open, done) with multiple approval, terminate, and
    cancel support. Once the assignment reaches the ``open`` state, its
    ``job_description_ids`` are surfaced on the employee via
    ``hr.employee.base._compute_extra_job_description_ids``.
    """

    _name = "employee_other_duties_assignment"
    _inherit = [
        "mixin.transaction_terminate",
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_open",
        "mixin.transaction_confirm",
        "mixin.many2one_configurator",
        "mixin.employee_document",
        "mixin.transaction_date_duration",
    ]
    _description = "Employee Other Duties Assignment"

    # Multiple Approval Attribute
    _approval_from_state = "draft"
    _approval_to_state = "open"
    _approval_state = "confirm"
    _after_approved_method = "action_open"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_done_policy_fields = False
    _automatically_insert_done_button = False
    _automatically_insert_open_policy_fields = False
    _automatically_insert_open_button = False

    _statusbar_visible_label = "draft,confirm,open,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "terminate_ok",
        "cancel_ok",
        "restart_ok",
        "open_ok",
        "done_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "action_done",
        "%(ssi_transaction_terminate_mixin.base_select_terminate_reason_action)d",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_open",
        "dom_done",
        "dom_terminate",
        "dom_cancel",
    ]

    # Sequence attribute
    _create_sequence_state = "open"

    # FIELD
    date = fields.Date(
        string="Date",
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
    )
    date_end = fields.Date(
        required=False,
    )
    type_id = fields.Many2one(
        string="Type",
        comodel_name="employee_other_duties_assignment_type",
        required=True,
        readonly=True,
        ondelete="restrict",
        states={
            "draft": [
                ("readonly", False),
            ],
        },
    )
    additional_job_id = fields.Many2one(
        string="Additional Job Position",
        comodel_name="hr.job",
        ondelete="restrict",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Job position held by the employee as an additional job "
        "position while this assignment is open. Required when the "
        "type requires an additional job position.",
    )
    require_additional_job = fields.Boolean(
        string="Require Additional Job Position",
        related="type_id.require_additional_job",
        store=False,
        help="Whether the selected type requires an additional job " "position.",
    )
    job_description_ids = fields.Many2many(
        string="Extra Job Descriptions",
        comodel_name="job_description",
        relation="employee_other_duties_assignment_2_job_desc",
        column1="eoda_id",
        column2="job_description_id",
        readonly=True,
        required=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
    )

    @api.model
    def _get_policy_field(self):
        res = super(EmployeeOtherDutiesAssignment, self)._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "open_ok",
            "done_ok",
            "cancel_ok",
            "terminate_ok",
            "reject_ok",
            "restart_ok",
            "restart_approval_ok",
            "manual_number_ok",
        ]
        res += policy_field
        return res

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.constrains(
        "type_id",
        "additional_job_id",
    )
    def _check_additional_job_required(self):
        """Require an additional job when the type demands one.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_additional_job_required_condition():
                error_message = (
                    _(
                        """
Context: Create or update an other duties assignment
Database ID: %s
Problem: The assignment type requires an additional job position
Solution: Select an additional job position
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_additional_job_required_condition(self):
        """Tell whether the additional job is present when required.

        Extension point: override to relax or tighten the rule without
        touching the error message.

        :return: True when valid; never raises
        """
        self.ensure_one()
        if not self.type_id.require_additional_job:
            return True
        return bool(self.additional_job_id)

    @api.onchange("additional_job_id")
    def onchange_job_description_ids(self):
        # Replace the descriptions with those of the selected job
        if self.additional_job_id:
            self.job_description_ids = self.additional_job_id.job_description_ids
