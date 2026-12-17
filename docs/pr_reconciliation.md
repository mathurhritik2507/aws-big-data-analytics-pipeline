# AWS draft PR reconciliation

As of 2026-12-17, PR #1 reports not mergeable. The feature head `0bb4486` is 15 commits ahead and four behind `main` (`d67fb40`), with common ancestor `9eddc9c`.

The only overlapping changed path in the two comparisons is `README.md`. Main adds a historical-model leakage caveat, a link to `scripts/evaluate_predeparture.py`, a qualified resume summary, and portfolio navigation. The feature branch adds offline regression instructions and duplicate-load caveats. Preserve both sets of changes when reconciling; do not restore the unqualified historical accuracy claim.

Review-only next steps: inspect the three README versions, prepare a combined README preserving main's caveats and the feature branch's offline section, and obtain owner approval before any merge or history rewrite. Then run `python -m unittest discover -s tests -v` on the reconciled feature branch. Do not run AWS resources. This note identifies the likely conflict path from comparisons, not an executed merge or a resolved conflict.
