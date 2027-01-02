# Workflow Steering — Branch, Push & PR Rules

## Per-Task Flow
1. Sync `main`, then create `task/<TASK-ID>-<short-name>` for exactly one task from `TASK.md`.
2. Implement the task and run the required local verification commands (see `tech.md`) for every layer touched.
3. Commit with Conventional Commits and push the branch to `origin`.
4. The user reviews the PR, checks CI, and merges to `main`. Never push directly to `main`.

## PR Description (Required on Every Push)
Every time a branch is pushed, the final response MUST include a ready-to-paste PR title and description:
- Title: the Conventional Commit summary.
- State the base (`main`) and compare (task branch) branches.
- Body follows `.github/pull_request_template.md`: `Task ID`, `Summary`, `Verification Checklist`.
- Tick only checks that were actually run; mark untouched layers as N/A.
- Include the GitHub "create pull request" link printed by `git push`.
- Note any CI job that is expected to fail and why.
