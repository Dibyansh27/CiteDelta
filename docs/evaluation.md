# Evaluation

## What was measured

The release pack contains 19 author-labeled claims attached to Prettier 2.8.8 → 3.0.0 and ESLint 8.57.0 → 9.0.0. It uses original Markdown and JSON tied to immutable upstream commits. The fieldguide pack contains 16 constructed cases covering paraphrases, negation, numbers, lost citations, moved sections, and conflicting evidence. Each retrieval query names one intended section. These are public development fixtures and have no independent annotator or held-out customer data.

The **positive** triage label means the answer's content needs attention. `changed`, `missing` and `review` are positive. A uniquely relocated identical section is scored as content-preserving and separately reported for link repair. Exact-status accuracy is a stricter measure. Calling a contradiction “review” counts as a correct alert and an incorrect exact status.

| Pack and method | True alerts | False alerts | Missed alerts | Exact statuses |
| --- | ---: | ---: | ---: | ---: |
| Real releases, flag changed files | 7 | 12 | 0 | — |
| Real releases, rules | 7 | 2 | 0 | 14 / 19 |
| Real releases, hybrid | 7 | 2 | 0 | 14 / 19 |
| Constructed prose, flag changed files | 10 | 6 | 0 | — |
| Constructed prose, rules | 10 | 4 | 0 | 6 / 16 |
| Constructed prose, hybrid | 10 | 1 | 0 | 13 / 16 |

The two real-release false alerts involve a single-line array formatting rule and cursor-position behavior. Both remain valid. The model could not confidently reconcile the edited surroundings. Baseline support checks can also abstain before the new claim is evaluated.

## Retrieval ablation

The same 18 questions are run against the newer snapshots in the relevant project directory. The target is one manually specified document and heading. We take the top ten passages, deduplicate their sections in order, and score the first three distinct sections. Missing targets receive zero reciprocal rank. The ranker uses only the input query and source text.

| Method | Correct first | Correct in first three | MRR@3 |
| --- | ---: | ---: | ---: |
| BM25 | 8 / 18 | 11 / 18 | 0.528 |
| BM25 + MiniLM with reciprocal-rank fusion | 14 / 18 | 17 / 18 | 0.843 |
| Fusion + MS MARCO reranking | 16 / 18 | 16 / 18 | 0.889 |

Reranking improves the first suggestion in this set but loses one top-three hit. The results file includes each question, its top result and rank. [Queries](../benchmarks/search.json) · [Results](../benchmarks/results.json)

## A failure that changed the design

The NLI model initially accepted the old claim that a synchronous `resolveConfigFile` variant exists. It assigned over 0.90 entailment to a passage about the returned configuration-file path, although the approved citation's `prettier.resolveConfigFile.sync(...)` symbol had disappeared. The current verifier also checks the approved citation's code literals and numbers before clearing a claim. That case now goes to review. It informed the design and is included in the development results.

## Reproduction

```sh
python -m pip install -c benchmarks/constraints.txt -e ".[models,test]"
python -m pytest -q
python -m benchmarks.run --hybrid --output measured.json --reports measured-reports
python -m benchmarks.run --hybrid --check
```

The evaluator verifies upstream byte hashes before scoring. The model-free benchmark uses `python -m benchmarks.run --check`. Each reference model revision is pinned in `citedelta/models.py`; quantized weights run on the ONNX CPU provider. CI checks alert precision and recall and the three retrieval metrics against the committed development reference. [Model code](../citedelta/models.py) · [Evaluator](../benchmarks/run.py)

## Boundaries

- Coverage is limited to registered claims and indexed Markdown or JSON. A misleading claim can remain misleading if a curator approves the wrong baseline citation. Changes to implementation code or to context outside the bound section can invalidate an answer without triggering an alert.
- The Markdown parser handles ATX heading paths, fenced examples and simple single-data-row pipe tables. Multi-row or ambiguous tables require review. JSON checks use typed exact equality, including on version-range strings. They do not interpret semver equivalence.
- NLI scores are model outputs, not calibrated probabilities. The decision threshold is 0.90. Changed sections with more than eight passages or truncated verifier input may need manual review. Lexical matches can also miss paraphrased quantities or units.
- The dense index is built in memory for a single audit. Very large corpora, multilingual verification, live provider reliability and public-runner latency have not been benchmarked.
