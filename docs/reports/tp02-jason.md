# Lab Report 2 – Agile Planning and Git Workflow (TP2)

**Course:** SWE 3402 – DevOps Laboratory · **Collaborator:** Glodi Jaison · **Repository:** `ddaniellasheryl-arch/tasktracker-api`

> **Note on the setup.** I joined this repository as a collaborator. The planning items the lab asks for (the ten user-story issues, milestones M1 to M4, and the project board) were already set up by the owner, Daniella Sheryl. With her agreement, I used these existing items instead of creating duplicates, and I focused on the workflow: a small pull request, review and merge, and checking the release state.

## 1. Planning items used

- **Issues:** the repository contains issues #1 to #10, created from `docs/backlog.md`. Each uses the user-story template with Given/When/Then acceptance criteria, a `type:story` label, an area label, a milestone and points. Issues #1 (delete a task), #2 (filter by status) and #3 (get one task) are closed and linked to merged pull requests.
- **Milestones:** M1 "Planned and versioned" (closed), M2 "Continuous integration" (2 of 5 issues closed), M3 "Containerised and deployed" and M4 "Operated and defended" (open).
- **Release v0.1.0:** the tag `v0.1.0` exists. It is an annotated tag and is an ancestor of `main`. The changelog has a dated `[0.1.0]` section with its link.

**What I took from the planning.** A story is only useful if its acceptance criteria can be checked from outside the code, because that is how a reviewer or the CI can decide it is done. Milestones turn a backlog into releases: M1 delivered the first increment, and the later milestones group the work by the course's next deliverables. Looking at the backlog, I would prioritise story #4 (reject unusable titles) next, because it is small, it changes only input validation, and it protects the data that every other story depends on.

## 2. My contribution: pull request workflow

I made one small, real change through the normal workflow:

| Item         | Detail                                                                                                              |
| ------------ | ------------------------------------------------------------------------------------------------------------------- |
| Branch       | `docs/document-error-responses`                                                                                   |
| Commit       | `docs(readme): document 400 responses for invalid requests`                                                       |
| Pull request | #49, reviewed and merged by the owner                                                                               |
| Change       | One paragraph under the API table, documenting the 400 responses for an invalid title and an invalid `done` value |

[Confirm and edit: if your friend left review comments on PR #49, state them here and how you handled them. If she did not, write "No review comments were left; the change was merged after review."]

My first commit landed on local `main` by mistake, because I skipped creating the branch. I moved it onto `docs/document-error-responses` before pushing, so it reached GitHub only through the pull request.

## 3. Problem: a commit that failed the Conventional Commits check

The lab's `verify.sh` reported one failure: a commit subject that was not in Conventional Commits format. The commit was `90e7164 Revert "feat: demonstrate blocked merge on failing sast check"`.

**Cause.** Git writes the subject of a revert automatically as `Revert "<original subject>"`, which doesn't match the format the lab checks. The revert itself was a good change. It reverted `148f188`, which had changed `app/notify.py` to call `subprocess.check_output(command, shell=True)`. That introduced a command-injection risk. The revert restored the safe version, which runs the command without a shell.

**Options considered.**

1. Leave the commit and explain it in the report. This was the first choice, but the check would still fail.
2. Add a new commit through a pull request. This cannot change an existing commit message, because the check reads the whole history.
3. Rewrite the history of `main`. This changes the hash of every commit after the revert, so it affects everyone who has a copy of the repository.

**Decision.** The owner and the instructor agreed to option 3, and the owner asked me to carry it out. I chose the smallest change that makes the check pass.

**Steps taken.**

1. Created a local backup branch (`backup-main-before-rewrite`) and pushed it to GitHub.
2. Ran `git rebase -i --rebase-merges 90e7164~1`. The `--rebase-merges` option keeps the pull request merge commits, which the lab also checks for. I changed `pick` to `reword` for the revert only.
3. Changed the message to `fix: undo shell=True in notify hook`. My first attempt used `revert:`, which is not one of the types the check accepts, so I repeated the rewrite with `fix:`.
4. Ran the checks: no commit subject failed the format, `v0.1.0` was still an ancestor of `main`, and the merge commits were still there.
5. The owner temporarily disabled the protection rule for `main`. I ran `git push --force-with-lease origin main`. The lease makes the push fail if anyone pushed in the meantime. The first attempt was rejected while protection was still on, so nothing changed on GitHub until the owner had disabled the rule.
6. The owner restored the protection rule. [Confirm with her: did she also resynchronise her clone and rebase her open branch `feat/tp6-kubernetes`?]

**Result.** `verify.sh` now reports 14 passed, 0 failed and 1 skipped. The skipped check is the story tests, which need Flask and pytest, and those were not installed in my environment.

**What I would do differently.** I would have checked how many commits the rewrite would touch before asking for it. It changed every hash from `90e7164` onward, including pull requests #47 to #50, and it needed the owner to rebase an open branch. A safer first step would have been to ask the instructor whether the check could be explained in the report instead.

## 4. Answers to the lab questions

**Q1. Why must each acceptance criterion be observable from outside the code?**
Because the people who decide whether a story is done (the product owner, the reviewer and the CI) don't read the implementation. They send a request and look at the status and body. Story #1, for example, says `DELETE /tasks/1` returns 204 and the task no longer appears in `GET /tasks`. Anyone can check that, and a refactor that keeps the behaviour keeps the test passing.

**Q2. Which story would you split before planning it into a sprint, and how?**
Story #9, "each tag is deployed to Kubernetes automatically", at 8 points. It combines three things with different risks: getting the manifests to run, automating the deployment from a tag, and promoting to production safely. I would split it into (a) apply the manifests by hand, (b) a workflow that deploys each tag to a staging environment, and (c) production behind an approval with a rolling update. Each part can be tested separately.

**Q3. Why is the review WIP limit as low as in progress? What should a partner do when in progress is full?**
Work sitting in review hasn't delivered anything until it is merged, and a long queue hides blocked work while people start new cards. A low limit makes the team finish work first. When in progress is full, you don't pull another card. You review a partner's pull request, pair on their story, or fix whatever is blocking a card.

**Q4. Which definition-of-done items can a machine verify?**
In this repository, a machine can check that `make lint` and `make test` pass, and that commit messages follow the Conventional Commits format (the `verify.sh` check). Branch protection enforces merging through a pull request. A machine cannot judge whether the acceptance criteria are really met, whether the tests are meaningful, the quality of a review, or whether the README is accurate. Those still need a person.

**Q5. Why forbid force pushes and deletions on `main`? What would happen without "dismiss stale approvals"?**
A force push rewrites shared history, which can remove other people's commits and break every copy of the repository. Section 3 of this report shows the cost: changing one message changed the hash of every later commit. Without "dismiss stale approvals", an author could be approved, push new unreviewed commits, and merge them under the old approval.

**Q6. Both pull requests changed `app/tasks.py`. Why did the second merge not conflict?**
Git's three-way merge compares both sides with their common ancestor. The changes touched different, non-adjacent parts of the file, so Git combined them automatically. A conflict only happens when both sides change the same line or lines next to each other.

**Q7. What does `Closes #1` do, and why use `Refs #1` in commit messages?**
A line such as `Closes #1` in a pull request description links the pull request to the issue, and merging into the default branch closes the issue. Commit messages use `Refs #1` instead, because a story usually takes several commits and is done only when the whole pull request is merged. A closing keyword in an early commit could close the issue too soon. My documentation pull request did not close an issue, because it was a small docs change with no issue.

**Q8. Rebase or merge? What happens to the history in each case?**
A merge adds a merge commit and keeps the history as it happened. A rebase replays the branch's commits on top of the new base, which gives new hashes and a linear history but rewrites it. I used a rebase in section 3, with `--rebase-merges`, so the pull request merges were kept. You must never rebase a shared branch that others have built on. `main` is shared, so the rewrite needed the owner's agreement and a force push.

**Q9. Annotated or lightweight tag? Why `0.1.0`? What next?**
`v0.1.0` is an annotated tag. Git reports its object type as `tag`, and an annotated tag records a tagger, a date and a message. Under semantic versioning, `0.y.z` means initial development, where the public API may still change, so `1.0.0` would promise stability. A bug fix would be `0.1.1`, and adding a backward-compatible feature such as story #4 would be `0.2.0`.

## 5. Declaration of generative-AI use

I used an AI assistant during this lab. It helped me find the cause of the Conventional Commits failure, and helped me plan and carry out the rewrite of the `main` history. In particular, the AI guided the interactive rebase, and I ran the commands myself on my own computer.
