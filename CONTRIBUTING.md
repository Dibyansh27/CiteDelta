# Help improve CiteDelta

If you can show a case where CiteDelta got an answer wrong, that’s useful even if you don’t write Python.

Please follow our [code of conduct](CODE_OF_CONDUCT.md) when you take part.

## Share an example

[Open an issue](https://github.com/Dibyansh27/CiteDelta/issues/new/choose) and tell us what the answer said, what changed in the docs and what CiteDelta reported. Two short paragraphs are enough. Make up names and numbers if your real example is private.

Please keep API keys, customer data and private documents out of issues, screenshots and test files. For a security problem, [report it privately](SECURITY.md).

## Make your first change

1. Browse the [good first issues](https://github.com/Dibyansh27/CiteDelta/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) or pick a small problem you found.
2. Click **Fork** on GitHub. Replace `YOUR-USERNAME` below with your own GitHub name.
3. Use Python 3.11 or newer. Run these commands in a terminal.

```sh
git clone https://github.com/YOUR-USERNAME/CiteDelta.git
cd CiteDelta
git switch -c my-change
python -m venv .venv
```

Activate the environment in PowerShell with `.\.venv\Scripts\Activate.ps1` or in macOS and Linux shells with `source .venv/bin/activate`. Then run the demo and tests.

```sh
python -m pip install -e ".[test]"
python -m citedelta demo
python -m pytest -q
python -m benchmarks.run --check
```

One optional model test normally skips. You don’t need model downloads to help with the docs, tables, JSON checks or reports.

## Where to look

| If you want to change… | Start here |
| --- | --- |
| How headings and tables are read | [corpus.py](citedelta/corpus.py) |
| How CiteDelta decides what to flag | [audit.py](citedelta/audit.py) |
| What a reader sees in a report | [output.py](citedelta/output.py) |
| The demo or its tests | [Demo files](citedelta/demo) and [test_demo.py](tests/test_demo.py) |
| Which passages get suggested | [retrieval.py](citedelta/retrieval.py) |

## Send a pull request

Keep the change focused. For a bug fix, add a small test that fails before the fix and passes after it. For docs, try the commands you changed and check the links.

Run `git status`, add just the files you changed with `git add FILE`, then commit and push your branch.

```sh
git commit -m "Describe what you changed"
git push -u origin my-change
```

On GitHub, open a pull request to `Dibyansh27/CiteDelta` on `main`. Explain what you noticed and how you checked your fix. If you’re unsure about part of it, say so. Please keep feedback friendly and specific.

## Adding test cases

For a made-up example, use [fieldguide](examples/fieldguide). Add the expected result to [its answer key](benchmarks/fieldguide.json) and explain why you chose it. For real docs, include the original license and [source details](examples/releases/sources.json). Keep the old examples so we can spot changes in results.

For model changes, follow the [test notes](docs/evaluation.md). Share the old and new results, including cases that got worse. Discuss a change to the claims file format in an issue first so existing files keep working.

Code contributions use the [MIT License](LICENSE).
