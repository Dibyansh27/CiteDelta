# CiteDelta

**Which answers need an update after the docs change?**

Imagine your help page says people on the Free plan can upload files up to 5 MB. Someone raises the limit to 10 MB in the product guide. The old answer is still sitting in your FAQ.

CiteDelta checks the answers you pick against two versions of your docs. It shows what changed and links to the lines worth reading. You decide what to rewrite.

[Try the demo](#try-the-demo) · [See a sample report](docs/demo.md) · [Contribute](CONTRIBUTING.md)

## Try the demo

You need Python 3.11 or newer. The demo runs offline with no extra packages or API key.

```sh
git clone https://github.com/Dibyansh27/CiteDelta.git
cd CiteDelta
python -m citedelta demo
```

```text
changed    free-upload  5 MB -> 10 MB
stable     pro-upload  The table value still matches.
1 answer to review, 0 links to fix, 2 claims checked
```

The rows switched places in the [new guide](citedelta/demo/after/guide.md). CiteDelta looks up each plan by name, so the Pro answer stays off your to-do list.

To see the old and new lines in a report, run `python -m citedelta demo --markdown report.md` and open `report.md`.

## A real example

Prettier changed its default for trailing commas from `"es5"` to `"all"`. Both options still appear in the docs. Searching for `"es5"` would find it, even though the old answer about the default is wrong.

CiteDelta checks the **Default** column under **Trailing Commas**. It flags that answer and leaves the one about indentation alone.

[Read the Prettier and ESLint report](docs/release-audit.md) or run it yourself with the files in this repo.

```sh
python -m citedelta audit --before examples/releases/before --after examples/releases/after --claims examples/releases/claims.jsonl --markdown report.md
```

## Use it with your docs

1. Pick an answer you want to keep up to date.
2. Point to the sentence, table cell or JSON value that backs it up.
3. Compare two folders or Git commits. Open the report to see which answers or links need a look.

[Walk through your first check](docs/guide.md) · [Check pull requests](docs/ci.md) · [Try the optional local models](docs/models.md)

### Where it can miss things

This is an early release. CiteDelta only checks the facts you list. If the code changes and the docs stay the same, it won’t catch that. It can also flag a harmless rewrite for review. The [test results](docs/evaluation.md) include examples of both correct and unnecessary alerts.

## Help improve CiteDelta

A good first contribution is a pair of short paragraphs that made CiteDelta flag the wrong answer. A clearer explanation or a test is welcome too.

[Report a problem](https://github.com/Dibyansh27/CiteDelta/issues/new/choose) · [Find a first issue](https://github.com/Dibyansh27/CiteDelta/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) · [How to contribute](CONTRIBUTING.md)

## License

CiteDelta uses the [MIT License](LICENSE). The Prettier and ESLint examples keep their [original licenses](examples/releases/licenses). You can check [where each file came from](examples/releases/sources.json).
