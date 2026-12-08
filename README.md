# Shinka Template

A GitHub repository template for an Azure DevOps-inspired delivery process. It
provides issue forms, a Projects provisioning script, GitFlow conventions,
GitVersion and tag-driven GitHub Releases. GitHub is not a feature-for-feature
replacement for Azure DevOps: in particular, issue-based test cases do not
provide Test Plans' execution history, suites, or reporting.

## Get started

1. Select **Use this template**, including all branches, when creating a repository.
   If you did not include all branches, create `dev`, `stage`, and `stable` from
   `main`. Enable Issues and Actions.
2. Follow [project setup](docs/projects.md) to create the labels and project,
   configure auto-add, and create backlog and sprint views.
3. Configure branch protection and required checks as described in
   [branching](docs/branching.md).
4. Adapt the CI workflow to build and test your application. This template has
   no application-specific build or deployment.
5. Follow [releases](docs/releases.md) to tag and publish a release.

Documentation: [work management](docs/projects.md), [branching](docs/branching.md),
and [versioning and releases](docs/releases.md).
