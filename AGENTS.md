Before publishing changes inside a listed plugin's source directory, increase its `.claude-plugin/plugin.json` version and matching version in the root `.claude-plugin/marketplace.json` together. This includes assets, scripts, and references: Claude Code keeps its cached copy when the version stays unchanged.

Enable the release guard in each publishing clone with `git config core.hooksPath .githooks`. Before pushing, run `python3 scripts/check-plugin-releases.py --base <remote-main-commit> --head <candidate-commit>`; the pre-push hook checks the server's advertised main commit automatically. Run `python3 tests/check-plugin-releases/test_check.py` after changing the guard.

Edit and test skills in this checkout. To ship a skill update, push or merge the tested change to GitHub `main`. On the Owner Operator machine, run `python3 scripts/install-owner-skills.py` from the repo root and verify the installed skill contains the published change.
