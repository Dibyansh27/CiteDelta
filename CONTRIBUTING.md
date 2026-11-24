# Contributing to CiteDelta

A false alarm or missed change makes a good first contribution. A case can be as small as one approved sentence and two versions of one paragraph.

1. Fork the project, clone it and create a branch. Install the test dependencies with `python -m pip install -e ".[test]"`.
2. Add a regression test under `tests/` for a parser, citation or CLI failure. Run `python -m pytest -q`.
3. To extend the public evaluation, add an atomic claim to the relevant `examples/*/claims.jsonl` and its expected status to `benchmarks/<pack>.json`. For retrieval, add a question and its intended source section to `benchmarks/search.json`. Explain how you determined the label. Record multiple plausible answers in the PR if the question is ambiguous.
4. Use invented fixtures in `examples/fieldguide` or license-compatible public sources with provenance. For real releases, preserve the upstream bytes and license, add a commit-pinned source URL and SHA-256 digest to the source manifest, and check both versions.
5. Run `python -m benchmarks.run --check`. For model or ranking changes, install `.[models]` and run `python -m benchmarks.run --hybrid --output candidate.json`. Include before/after results and at least one failure in the PR.

Useful open tasks include adding evidence from a third real project, implementing an unambiguous multi-row Markdown table binding, and adding non-English claim packs with a suitable verifier. Discuss a new claim kind in an issue before changing the public registry format.

The committed benchmark is a development set. Preserve old examples when fixing failures and disclose when a case informed the implementation. A benchmark change can legitimately move the aggregate scores. Update the stored reference report only with an explanation the reviewer can reproduce.

Code contributions use the repository's MIT license. Upstream examples retain their original licenses.
