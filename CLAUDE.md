# CLAUDE.md

## Workflow for changes

Every change to this repo goes through a ticket and a pull request:

1. Open a GitHub issue describing the change (`gh issue create`).
2. Do the work on a new branch named `issue-<N>-<short-slug>`.
3. Push the branch and open a PR into `main` whose description contains `Fixes #<N>`.
4. Leave the PR for the owner to review and merge.

Never commit or push directly to `main`, and don't merge PRs unless asked.
