# Contributing to lipq

**English** · [한국어](CONTRIBUTING.ko.md)

## Branches and pull requests

- Branch from `develop` as `feature/<name>` or `bugfix/<name>` and open the pull request against `develop`.
- Use `release/<X.Y.Z>` or `hotfix/<X.Y.Z>` for pull requests into `main`. After a release or hotfix, return the changes to `develop` from `chore/backmerge-v<X.Y.Z>`.
- Update your branch against the base and pass the required checks. Pull requests merge with a merge commit. Both `main` and `develop` require a pull request.
- Write commit messages in Korean. Write pull request descriptions and release notes in English and Korean. Update both versions of any documentation in the same pull request.

## Before pushing

Run `python3 scripts/check_docs.py` and `git diff --check`. Use media that has been cleared for redistribution when adding public fixtures. Run the configured pre-commit and staged security checks before committing.

When a Rust workspace exists, run its configured formatting, linting, and test commands as well.

## Releasing

The [roadmap](docs/ROADMAP.md) tracks the first application build and release workflow. When preparing a release, update both changelogs, merge the release branch into `main`, and use an annotated `vX.Y.Z` tag that matches the application version. Backmerge the release into `develop` through a pull request.

## License

Contributions are dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at the recipient's option.
