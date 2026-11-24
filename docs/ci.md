# Review documentation changes in CI

CiteDelta's composite action consumes base and head commits from a checkout with history. Publish the tool repository first, then replace `OWNER/CiteDelta@FULL_COMMIT_SHA` below with the repository and immutable commit you reviewed. The target project must already contain a reviewed claims registry in its base revision.

```yaml
name: Audit support answers
on: pull_request
permissions:
  contents: read
jobs:
  citations:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - id: citations
        uses: OWNER/CiteDelta@FULL_COMMIT_SHA
        with:
          base: ${{ github.event.pull_request.base.sha }}
          head: ${{ github.event.pull_request.head.sha }}
          docs: docs
          claims: support/claims.jsonl
          engine: rules
          fail-on-impact: 'true'
      - uses: actions/upload-artifact@v4
        if: always() && steps.citations.outputs.report != ''
        with:
          name: citation-audit
          path: |
            ${{ steps.citations.outputs.report }}
            ${{ steps.citations.outputs.markdown }}
```

The action creates JSON and Markdown files in the runner's temporary directory. Set `engine: hybrid` for the CPU model pipeline. The first model-assisted run on a fresh runner downloads the relevant weights. A local reproduction uses the same `citedelta git-audit` command with the two commit IDs from the pull request.
