# Sprint 1 GitHub and submission checklist

**Student:** [Name, roll number, section]  
**Repository:** [Paste the real repository URL after pushing]  
**Sprint 1 milestone:** [Paste actual URL]  
**Sprint 1 CI run:** [Paste actual URL]  
**Sprint 1 release or tag:** [Paste actual URL]

## Prepare the repository

1. Create the repository under the GitHub account or organisation used for the course. Use the course’s private-repository and instructor-access instructions. For the solo workflow, record the arrangement confirmed by the instructor.
2. Use the Sprint 1 archive for the first submission if keeping its history separate from later stages. Complete the solo minutes and owner fields. Add the proposal, Sprint 1 backlog, Makefile, source, sample input and CI to the same repository.
3. Create a GitHub Projects board with Backlog, Sprint To Do, In Progress, In Review and Done. Create the Sprint 1 milestone, copy in the relevant stories, and assign each to yourself. Add at least 12 total backlog stories.
4. Record actual solo stand-up updates in a pinned issue and use your own account’s real commits and pull requests. Follow the instructor’s directions for the solo review or approval requirement.
5. When the Sprint 1 commit is ready and CI passes, apply `v0.1` to it and confirm the tag opens. Use the same repository for subsequent sprint commits and tags.

Example commands for an empty repository. Replace the URL before running them:

```sh
git init -b main
git add .
git commit -m "feat: implement CampusBook Sprint 1 core"
git remote add origin https://github.com/YOUR-OWNER/YOUR-REPOSITORY.git
git push -u origin main
git tag -a v0.1 -m "Sprint 1 OS core"
git push origin v0.1
```

When ready to submit, provide the final minutes, the assignment/contribution record and the repository link. See [Sprint 1 manual](README.md) for review preparation.
