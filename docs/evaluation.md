# What the tests found

In a small check of two real releases, **7 of 19 facts needed attention**. CiteDelta flagged all seven and also asked for two unnecessary reviews. Flagging every fact in a changed file would have sent all 19 to a reviewer.

These examples helped us build CiteDelta. We wrote the claims and picked the expected results ourselves. They give you a way to check a change on your own computer. They can’t tell you how often CiteDelta will be right on your docs.

## Which answers needed a second look?

The [real examples](../examples/releases) compare Prettier 2.8.8 with 3.0.0 and ESLint 8.57.0 with 9.0.0. The [made-up guide](../examples/fieldguide) has 16 claims that cover changed numbers, reworded sentences, moved sections and conflicting statements.

| Check | Correct alerts | Extra alerts | Missed alerts | Exact results |
| --- | ---: | ---: | ---: | ---: |
| Real releases, flag every changed file | 7 | 12 | 0 | — |
| Real releases, rules | 7 | 2 | 0 | 14 / 19 |
| Real releases, rules and models | 7 | 2 | 0 | 14 / 19 |
| Made-up guide, flag every changed file | 10 | 6 | 0 | — |
| Made-up guide, rules | 10 | 4 | 0 | 6 / 16 |
| Made-up guide, rules and models | 10 | 1 | 0 | 13 / 16 |

An alert means `changed`, `missing` or `review`. If the right result was `changed` and CiteDelta said `review`, that counts as a correct alert but misses the exact result. A section that moved without changing needs a link fix and is counted separately.

The two extra alerts in the real examples were about formatting arrays and keeping the cursor in place. Both answers were still right. The wording around them had changed.

## Did it find the right section?

For each of [18 questions](../benchmarks/search.json), we picked one section we expected to find. We took the first ten suggested passages, removed repeated sections and checked the first three different sections.

| Search method | Right section first | Right section in the first three |
| --- | ---: | ---: |
| Word matching (BM25) | 8 / 18 | 11 / 18 |
| Word matching plus MiniLM | 14 / 18 | 17 / 18 |
| Same search with a second model sorting the results | 16 / 18 | 16 / 18 |

The extra sorting improved the first suggestion, but pushed one useful result out of the top three. The [saved results](../benchmarks/results.json) include each question and the position of the expected section.

## A mistake that led to a fix

An earlier version accepted an answer saying `prettier.resolveConfigFile.sync(...)` still existed. The model found a passage about the configuration file path and missed that the exact function name had disappeared.

CiteDelta now checks numbers and code names in the old quote too. The example goes to a person for review. We kept it in the test set.

## Run the checks

From the project folder, run `python -m benchmarks.run --check` for the default checks. The script checks the original files against their [recorded hashes](../examples/releases/sources.json) before scoring.

For the optional models, use Python 3.11 on an x86-64 machine and run the following commands. The first run downloads model files.

```sh
python -m pip install -c benchmarks/constraints.txt -e ".[models,test]"
python -m pytest -q
python -m benchmarks.run --hybrid --check --output measured.json --reports measured-reports
```

The [test script](../benchmarks/run.py) compares the rate of correct alerts, the share of needed alerts found and three search scores against the saved results. [Model versions](../citedelta/models.py) · [How the models work](models.md)

## Limits

- An answer can go stale if the code changes but the docs stay the same. Changes outside the selected section can also slip through.
- Markdown support covers headings starting with `#`, fenced examples and simple tables with leading pipes. Tables with several rows need a unique row match. JSON values must match exactly, even when two version ranges mean the same thing.
- A model score of 0.90 is a cutoff. It doesn’t mean a decision is right 90% of the time. Sections with more than eight passages or text that gets cut short may need a person to check them.
- The search index lives in memory. We haven’t measured performance on very large collections, in other languages or with live chat services.
