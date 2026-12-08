# Work management

GitHub Projects is separate from the repository and is not copied by the
repository template. Use the provisioning script for every new repository:

```shell
gh auth login
gh auth refresh -s project
python scripts/provision_project.py --repo OWNER/REPOSITORY
```

Requires Python 3.9+, GitHub CLI, repository administration rights to create
labels, and permission to create and link a project. The project is created for
the repository owner by default; `--project-owner OWNER` selects another owner.
The script prints the project URL immediately after creation. If provisioning
is interrupted, rerun with `--project-number NUMBER` to finish the same
project; it reuses existing fields and labels. It does not change existing
field options or iteration settings.

The script creates type labels, a project, a Sprint iteration field with
two-week iterations starting today, Priority and Story points fields, and
links the repository. GitHub may create a small initial set of iterations;
manage the schedule in the field settings. Configure the built-in **Item added
to project** workflow and an **Auto-add to project** workflow for the
repository in the project UI. Linking alone does not add issues automatically.
Without auto-add, add issues to the project manually.

Create these views in the project UI:

| View | Layout | Filter or grouping |
| --- | --- | --- |
| Backlog | Table | Exclude Done; sort by priority or reorder items |
| Sprint | Board | Filter Sprint to current iteration; group by Status |
| Roadmap | Roadmap | Use dates and filter to epics and features |

Set project status as work progresses. Assign a Sprint and Story points during
planning; review unfinished work and move it to a later sprint or backlog.
GitHub's default status options are Todo, In Progress, and Done. Customize
them if your process needs more states. Available views and automation can
depend on your GitHub plan and permissions.

## Work item hierarchy

Use the issue forms and type labels to create Epic, Feature, User Story, Task,
Test Case, and Bug Fix issues. Use GitHub's native **sub-issues** to relate
Epic → Feature → User Story → Task / Test Case / Bug Fix. Each issue has one
parent; cross-cutting test cases and bugs may also be linked in issue text.
Use milestones for releases, labels for classification, and native issue
relationships for dependencies. The labels are repository-scoped; organization
issue types are optional and are not provisioned.

For each Test Case record preconditions, steps, expected result and actual
result. Create a separate issue or comment per execution when an audit trail is
needed. These are manual records, not an automated test management system.

Organization-owned projects can additionally be marked as templates in the
project settings. Personal projects cannot be marked as templates.
