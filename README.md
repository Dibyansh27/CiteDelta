# CiteDelta

**Find the support answers that need editing when your docs change.** Give CiteDelta two commits and a registry of answers your team has approved. It returns a review queue with the old citation, current evidence, and the specific claim at risk. Run it locally or as a pull-request check.

For example, Prettier 3 changed its default for trailing commas. The old value still appears throughout the new documentation as a valid option. A search for that value can find a convincing citation for the wrong answer. CiteDelta binds this claim to the **Default** column of the **Trailing Commas** section. On the actual release snapshots it reports:

```text
changed    prettier-comma  "es5" -> "all"
stable     prettier-indent  Compared the bound table cell.
changed    eslint-node  ^12.22.0 || ^14.17.0 || >=16.0.0 -> ^18.18.0 || ^20.9.0 || >=21.1.0
missing    eslint-globals  The bound JSON pointer is absent.
```

[Browse the release audit with linked evidence](docs/release-audit.md) · [Reproduce the benchmark](docs/evaluation.md) · [Contribute a failure case](CONTRIBUTING.md)

## Try a real release diff

From a source checkout or the extracted source ZIP, use Python 3.11 or newer. This first command uses only the standard library and the bundled snapshots.

```sh
python -m citedelta audit --before examples/releases/before --after examples/releases/after --claims examples/releases/claims.jsonl --markdown report.md --json report.json
```

For model-assisted review, install the optional dependencies and switch the engine.

```sh
python -m pip install -e ".[models]"
citedelta audit --before examples/fieldguide/before --after examples/fieldguide/after --claims examples/fieldguide/claims.jsonl --engine hybrid --markdown report.md --json report.json
```

The first hybrid run downloads the model files from Hugging Face as needed. Inference runs locally on the CPU using ONNX Runtime. A later run can use the same cache with `HF_HUB_OFFLINE=1`. The tested neural configuration uses x86-64. The rules engine works without model weights, an API key or a network connection.

## Track your own answers

Start with one answer that people actually rely on. Split it into independently reviewable claims. Give each claim a stable ID, an answer ID and a citation relative to the documentation root. The prose claim must express a complete assertion so the verifier can evaluate it by itself.

```json
{"id":"sync-interval","answer_id":"getting-started","kind":"json","path":"defaults.json","pointer":"/sync/interval_seconds","expected":30,"claim":"The default sync interval is 30 seconds."}
```

Store one JSON object per line in `claims.jsonl`. The three binding types serve different evidence.

| Binding | Required fields | What it checks |
| --- | --- | --- |
| `json` | `pointer`, `expected` | A typed value at an RFC 6901 pointer, including nulls and array elements |
| `cell` | `section`, `column`, `expected` | A named column of one unambiguous single-data-row Markdown pipe table. Expected values are strings after removing surrounding code ticks |
| `prose` | `section`, `quote` | An exact, unique quote from the approved baseline. Changes go through evidence retrieval and verification in hybrid mode |

Use ATX Markdown headings such as `## Limits`. For nested sections, supply the full title chain, for example `Guide / Limits`. The registry records a human-approved relationship between a claim and its source. A baseline that fails its binding check stops the audit. [Real registry](examples/releases/claims.jsonl) · [Prose examples](examples/fieldguide/claims.jsonl)

Once the docs and registry are committed, compare revisions directly:

```sh
citedelta git-audit --repo . --base v1.4.0 --head HEAD --docs docs --claims support/claims.jsonl --engine hybrid --fail-on-impact --json report.json
```

The Git path reads committed blobs and takes the registry from the base revision. A proposed edit to the registry cannot silently remove a check from that comparison. Uncommitted files are outside its scope. Add `--markdown report.md --web-url https://github.com/OWNER/REPO` for commit-pinned GitHub links.

The CLI returns **0** for a completed audit, **1** for an input or runtime failure, and **2** when `--fail-on-impact` finds an affected answer or a citation to repair. JSON reports include claim-level decisions, source hashes, affected answer IDs, moved citations and model scores. [Reusable GitHub Action](action.yml) · [CI example](docs/ci.md)

## How a changed sentence is checked

1. **Check the original citation.** Exact JSON values, table cells and unchanged sections can be decided without inference. A unique identical section under the same heading in the source's directory tree becomes a citation repair.
2. **Retrieve possible evidence.** For changed prose, search within its bound section. For a missing section, search its original directory subtree for suggested replacements. BM25 and MiniLM dense retrieval produce ranked lists. Reciprocal-rank fusion shortlists up to 16 passages for a cross-encoder to rerank.
3. **Test the claim.** A DeBERTa natural-language inference model evaluates the approved quote and the retrieved current passages. Scores above the configured threshold can identify support or contradiction. Conflicting evidence, truncation, or incomplete section coverage triggers human review. To confirm support, the passage must also preserve numbers and inline-code literals from both the claim and its approved quote.
4. **Return evidence.** A suggested replacement for a missing citation stays a suggestion until a maintainer reviews it. The report distinguishes exact matches, model judgments and unresolved cases.

The models serve three distinct roles. [Sentence Transformers MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) · [MS MARCO cross-encoder](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2) · [DeBERTa NLI verifier](https://huggingface.co/cross-encoder/nli-deberta-v3-small)

## Optional retrieval-augmented repair drafts

A maintainer can request a draft for one flagged claim using a local or hosted OpenAI-compatible chat-completions endpoint. Set `CITEDELTA_API_KEY` if the endpoint needs credentials. The endpoint receives the selected claim and its current candidate evidence. The returned JSON must identify an evidence ID and quote its text exactly. CiteDelta checks the proposed answer against the quote and surrounding evidence with the local verifier before emitting a draft for human review.

```sh
citedelta draft --report report.json --id backups --endpoint http://localhost:11434/v1/chat/completions --model YOUR_LOCAL_MODEL
```

The example assumes the fieldguide report and an already running compatible server. A rejected draft exits with code 1. The adapter has a local HTTP contract test. Generation quality and cost vary by provider and are outside the published benchmark.

## What the evaluation found

On **19 authored claims grounded in two real releases**, the hybrid audit flagged all **7** claims labeled as needing review and raised **2** false alerts. A changed-file rule raised **12** false alerts. Exact JSON and table bindings produced much of this improvement. On the separate **16-claim prose fixture**, semantic verification cut false alerts from **4 to 1** relative to the rules engine.

On **18 authored source-finding queries**, the intended section ranked first **8 times with BM25**, **14 with hybrid retrieval**, and **16 after reranking**. Hybrid retrieval alone placed the correct section in the top three more often. These small public development fixtures support debugging and comparison. [Methods, error cases and limitations](docs/evaluation.md) · [Machine-readable results](benchmarks/results.json)

## License and contributions

CiteDelta code and original fixtures use the MIT license. The bundled Prettier and ESLint materials retain their upstream licenses. Model weights are fetched at pinned revisions. [Project license](LICENSE) · [Source manifest](examples/releases/sources.json) · [Upstream licenses](examples/releases/licenses) · [Contribution guide](CONTRIBUTING.md)
