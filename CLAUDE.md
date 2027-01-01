# lipq

The repository currently contains the project specification. Start with `docs/PLAN.md`, `docs/ROADMAP.md`, and `docs/HISTORY.md`. Follow the EmotionQ Labs open-source policy used by the sibling projects.

- Keep English and Korean documentation in pairs. `CLAUDE.md` is English.
- Branch from `develop` as `feature/*` or `bugfix/*` and submit pull requests into `develop`. Use `release/*` and `hotfix/*` for `main`.
- Run `python3 scripts/check_docs.py` and `git diff --check` before pushing. Run the configured pre-commit and staged security checks before committing.
- Project code and contributions are licensed under `MIT OR Apache-2.0`. Record model, data, and weight terms when adding an inference backend.
