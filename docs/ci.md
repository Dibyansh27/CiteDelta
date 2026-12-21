# Check answers on a pull request

This example runs CiteDelta whenever someone opens or updates a pull request. It saves a report you can download from GitHub Actions.

First, add your docs to `docs/` and your list of facts to `support/claims.jsonl` on the base branch. The [first check guide](guide.md) shows how to write that file. Then save this workflow as `.github/workflows/check-answers.yml` in your project.

```yaml
name: Check support answers
on: pull_request
permissions:
  contents: read
jobs:
  answers:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false
      - id: check
        uses: Dibyansh27/CiteDelta@v0.1.0
        with:
          base: ${{ github.event.pull_request.base.sha }}
          head: ${{ github.event.pull_request.head.sha }}
          docs: docs
          claims: support/claims.jsonl
          fail-on-impact: 'true'
      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        if: always() && steps.check.outputs.report != ''
        with:
          name: answer-report
          path: |
            ${{ steps.check.outputs.report }}
            ${{ steps.check.outputs.markdown }}
```

The checkout includes both commits. CiteDelta uses the claims file from the base branch, so the pull request can’t quietly drop a check by editing that file.

With `fail-on-impact: 'true'`, the check fails if an answer or a link needs attention. Set it to `'false'` if you just want the report. The action uses the offline rules by default. Set `engine: hybrid` to download and run the [optional models](models.md).

Reports include excerpts from your docs. Check who can download workflow files before using this with private material. For a fixed version of the action, you can replace `v0.1.0` with the full commit ID you reviewed.
