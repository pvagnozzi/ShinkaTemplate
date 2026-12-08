# Branching and pull requests

The long-lived flow is `dev` → `stage` → `stable` → `main`. These branches
represent integration, staging, release candidate, and production respectively;
they do not deploy anything by themselves.

1. Create `feature/<issue>-<short-name>` or `bugfix/<issue>-<short-name>` from
   `dev` and open a pull request into `dev`.
2. Promote tested commits by pull request from `dev` to `stage`, then `stage`
   to `stable`, then `stable` to `main`.
3. For an urgent production fix, create `hotfix/<issue>-<short-name>` from
   `main`, test it, and open a pull request into `main`. Back-merge `main` into
   `stable`, then `stable` into `stage`, then `stage` into `dev` through pull
   requests before the next promotion. Do not silently drop release commits
   when resolving conflicts.
4. Tag the production commit as described in [releases](releases.md).

Use merge commits for promotions and back-merges to preserve ancestry. A
hotfix bypasses normal staging; use the team's emergency approval and testing
process before merging. Changes on these branches are not automatically
promoted or deployed.

Configure rulesets or branch protection on all four long-lived branches:
require pull requests, appropriate approvals and the **Branch policy** and
**GitVersion** checks, restrict direct pushes and deletion, and restrict who
can bypass rules. Protect release tags (`v*`) with a tag ruleset. Add your
application build and test checks when available. Protection is an administrator
setup step and is not inherited automatically from a repository template.

The policy workflow checks branch names and allowed pull request directions,
but is effective as enforcement only when required by protection rules. It
does not validate that a hotfix really originated from `main`, approvals,
environment deployments, or back-merges.
