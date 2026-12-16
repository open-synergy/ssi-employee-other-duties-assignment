/* Copyright 2026 OpenSynergy Indonesia
   Copyright 2026 PT. Simetri Sinergi Indonesia
   License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */

odoo.define("ssi_employee_other_duties_assignment.hr_employee_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/hr_employee/02-edit.md
    // Delta-only: navigation and the Edit step come from the base work
    // instruction of ssi_hr_employee; only the additional field is
    // exercised.
    tour.register(
        "ssi_employee_other_duties_assignment_hr_employee_edit",
        {
            test: true,
            url: "/web",
        },
        [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Human Resource app",
                trigger: '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
            },
            {
                content: "Open the Employees menu",
                trigger: '.o_menu_sections [data-menu-xmlid="ssi_hr.hr_employee_menu"]',
                run: function (actions) {
                    // Employees is the landing menu: the click reloads the same
                    // action, so mark the control panel and wait for a fresh one.
                    $(".o_control_panel").addClass("oe_tour_stale");
                    actions.click();
                },
            },
            {
                content: "Employees list is displayed",
                trigger: ".o_control_panel:not(.oe_tour_stale)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Open the employee",
                trigger: ".o_data_row:contains(TOUR-EODA-EMPLOYEE) .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Click the Edit button",
                trigger: ".o_form_button_edit",
                extra_trigger: ".o_form_view",
            },
            {
                content: "Form is now editable",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only.
                },
            },
            // -- Additional Fields: HR Settings tab.
            {
                content: "Click the HR Settings tab",
                trigger: ".o_notebook .nav-link:contains(HR Settings)",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            {
                content: "Manual Additional Job Positions field is displayed",
                trigger:
                    ".o_notebook .tab-pane.active " +
                    ".o_field_widget[name='manual_additional_job_ids']",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Select a manual additional job position",
                trigger:
                    ".o_notebook .tab-pane.active " +
                    ".o_field_widget[name='manual_additional_job_ids'] input",
                run: "text TOUR-EODA-JOB",
            },
            {
                content: "Pick the job position from the dropdown",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR-EODA-JOB)",
            },
            // -- Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },
            {
                content: "Record is saved",
                trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
