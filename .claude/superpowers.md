# When to use each skill

Use these at these moments without being asked. Where a skill and `CLAUDE.md` disagree, `CLAUDE.md` wins.

| Moment | Skill |
|---|---|
| A new feature or screen whose shape isn't clear yet | brainstorming (ask Devin only what only he can decide, one plain question at a time) |
| A change across several files, or to logins, saved data or payments | writing-plans, then executing-plans |
| New logic, or a bug fix | test-driven-development |
| Something broken: a bug, a failing test, a failed deploy | systematic-debugging, before any fix |
| Before a big change is merged | one review with `/code-review`, plus `/security-review` for logins, saved data or payments. They stand in for requesting-code-review, so don't run both |
| Review comments on a pull request | receiving-code-review |
| Before saying something works | verification-before-completion, with the checks in `CLAUDE.md` |

## Where this repo wins

- Small and clear requests: just do them. No brainstorming, no written plan.
- Branches: work on the session's branch. Skip using-git-worktrees.
- Finishing: push and open a pull request. Skip the menu in finishing-a-development-branch.
- Plans and specs: keep them in the session. Don't commit them.
- Tests: wording doesn't need a failing test first. Model numbers are tuned with the backtest in
  `tests/tools/`, not by a unit test alone.
- Scheduled briefings follow their own prompt. They don't plan, review or open pull requests.
- Subagents use up Devin's limits. Default to executing-plans; use subagent-driven-development or
  dispatching-parallel-agents only when he asks.
