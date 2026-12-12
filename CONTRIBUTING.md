# Contributing

## Branches

Work from a GitHub issue, on one branch per issue, created from the latest `main`:

| Type | Example |
| --- | --- |
| Feature | `feat/12-excel-export` |
| Fix | `fix/31-empty-state` |
| Docs | `docs/28-filming-spec` |

The number is the issue number. `chore/m0-setup` was a one-time exception for the initial setup.

## Pull requests

1. Open every PR into `main`. Nobody pushes to `main` directly.
2. Fill in the PR template and link the issue with `Closes #12`.
3. Wait for CI (ruff and pytest) to pass.
4. Get one review, from the other teammate. No self-approval.
5. **Squash merge**, then delete the branch.

## Checks

With Python 3.12 and pip 25.1 or newer:

```bash
pip install --group dev
ruff check .
pytest
```

## Data

Videos, model weights and unblurred frames never go into git. This also applies to images pasted into issues and PRs. See [docs/data.md](docs/data.md).

Rules for coding agents are in [AGENTS.md](AGENTS.md).
