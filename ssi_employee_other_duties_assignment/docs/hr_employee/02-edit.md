# Edit Employee

> **Module:** `ssi_employee_other_duties_assignment`\
> **Extends:** ssi_hr_employee — model `hr.employee`, aksi `02-edit`

## Additional Pre-Condition

- **Module:** `ssi_employee_other_duties_assignment` is installed.

## Additional Fields

- Anchor: after Flow step 3 (**Edit** button) of the base instruction, the field below
  can be changed in step 4. It is optional.
  - **Manual Additional Job Positions**: Select one or more job positions that the
    employee holds in addition to the main job position, entered by hand. It is on the
    **HR Settings** tab, right after **Additional Job Positions**.
- **Additional Job Positions** is no longer edited directly. It is the combination of
  **Manual Additional Job Positions** and the additional job position of every Employee
  Other Duties Assignment of the employee that is **On Progress**.

## Modified Validation

- Saving fails when the **Job Position** is changed to a job position the employee holds
  as an additional job position through an Employee Other Duties Assignment that is **On
  Progress**. End that assignment first.

## Additional Post-Condition

- When an Employee Other Duties Assignment of the employee reaches **On Progress**, its
  additional job position appears in **Additional Job Positions**. It is removed again
  when the assignment is **Done**, terminated, or cancelled. Manual entries stay.
