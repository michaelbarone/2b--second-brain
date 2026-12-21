---
name: review-task
kind: module-op
module: product-requirements
load-before: Operation: review-task
commands:
  - {"name": "review-task", "args": "<task | epic>", "description": "Review a built task against its requirements and acceptance criteria"}
---

# Operation: review-task

Part of Product Requirements: read `modules/product-requirements/module.md` first.

- **`Operation: review-task <task | epic>`** (run by the vault agent once a coding agent stops at `built`; with an epic, reviews each of its `built` tasks in order)
  1. Read the task, its Agent record, the requirements it covers with their acceptance criteria, and the epic's no-gos.
  2. For each acceptance check, find the evidence: the Agent record's entry and, where the repo is reachable, the changed files, the diff and the test results (running tests only on the user's yes). Mark each check `confirmed`, `not met` or `can't verify`.
  3. Check that what the task must preserve still holds, that nothing outside the task was built (a no-go, or work tracing to no requirement), and that `built-against` matches the PRD's current MAJOR.
  4. **Report and ask:** present the findings to the user, task by task: each check with its status and evidence, what must be preserved, and anything built outside the task, with a recommendation (`done` when every check is confirmed, back to `in-progress` otherwise). Checks marked `can't verify` are listed for the user to confirm or test. Change nothing until the user decides, and never set `done` without their yes, matching core's rule that nothing is marked Done unconfirmed. **On the user's yes to `done`:** set `status: done`, write a dated `## Review` section listing each check with its evidence and the user's approval, and pass notes on to the next task in the epic. **Sent back:** set `status: in-progress`, write what's missing into the task's notes, and record the review in `## Review`. Undecided tasks stay `built`.
  5. New questions in the Agent record become PRD open questions; a deviation that changes a requirement goes through `update-prd`.
