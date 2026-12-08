# GitHub Actions manual

The `workflows/` folder holds the automated checks. The core workflow builds the C++ program on Ubuntu, runs the terminal self-checks, and verifies the safe and unsafe 500-thread counts. The full-project workflow starts Docker Compose and runs the API integration tests. The Sprint 1 archive includes the core workflow.

After pushing to the student’s repository, open **Actions** to see the actual run tied to the commit. Record that link in the [Sprint 1 submission checklist](../docs/sprint-1/GITHUB-SUBMISSION.md).
