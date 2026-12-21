# Check your first answer

Start in the folder you cloned. This walkthrough uses the same files as `python -m citedelta demo`. You can change a value, run the check again and see what happened.

## 1. Find the answer and its source

Our FAQ says “On the Free plan, you can upload files up to 5 MB.” Open the [old guide](../citedelta/demo/before/guide.md) and find the row for Free.

| Plan | Max file size |
| --- | --- |
| Free | 5 MB |
| Pro | 25 MB |

## 2. Write down what to check

A **claim** is one fact in an answer. Save each fact on its own line in `claims.jsonl`. Here’s the first line from the [demo file](../citedelta/demo/claims.jsonl).

```json
{"id":"free-upload","answer_id":"free-faq","claim":"On the Free plan, you can upload files up to 5 MB.","kind":"cell","path":"guide.md","section":"Upload limits","row":{"Plan":"Free"},"column":"Max file size","expected":"5 MB"}
```

- `id` is a unique name for the fact. Use the same `answer_id` for facts from the same FAQ answer.
- `claim` is the sentence you want to check.
- `path` is the file inside each docs folder. Use forward slashes.
- `section` is the heading without the `#`. For a heading inside another heading, write `Guide / Upload limits`.
- `row` tells CiteDelta which plan to follow. `column` says which value to read. `expected` is what the old guide should say.

If the old guide doesn’t match, CiteDelta stops. Check the path, heading, row and value before trying again.

## 3. Run the check

```sh
python -m citedelta audit --before citedelta/demo/before --after citedelta/demo/after --claims citedelta/demo/claims.jsonl --markdown report.md --json report.json
```

Open `report.md`. The Free plan needs attention. The Pro plan still allows 25 MB.

On Windows, save the report on the same drive as the docs for clickable links. Across drives, the report shows file names and line numbers instead.

Try changing `10 MB` back to `5 MB` in the [new guide](../citedelta/demo/after/guide.md) and run the same command again. Both answers should now say `stable`. Change it back to `10 MB` when you’re done.

For your own project, replace the two folders and the claims file in the command. Save the reports outside both folders. The check reads Markdown and JSON files, skips hidden files and leaves your answers alone.

## What the results mean

| Result | What to do |
| --- | --- |
| `changed` | Compare the old and new values. Update the answer if needed. |
| `missing` | Look for a new source. A suggested match can be wrong. |
| `review` | Read the passage. A wording change or a repeated heading can cause this. |
| `moved` | The same section turned up in a different file. Fix the link. |
| `stable` | The part you selected still matches. |
| `supported` | An optional model thinks the edited text still supports your answer. |

Several claims can belong to one answer. The summary counts that answer once. Links to fix are counted separately.

## Other ways to point to a fact

**A sentence in a guide**

```json
{"id":"backups","answer_id":"faq-backups","claim":"Backups are kept for 30 days.","kind":"prose","path":"manual/guide.md","section":"Archive retention","quote":"All backups are retained for 30 days before deletion."}
```

Copy a quote that appears exactly once in the old section. If the section changes, the default check asks you to read it. [Try more examples](../examples/fieldguide/claims.jsonl).

**A value in a JSON file**

```json
{"id":"interval","answer_id":"sync-faq","claim":"Sync runs every 30 seconds.","kind":"json","path":"defaults.json","pointer":"/sync/interval_seconds","expected":30}
```

For `{"sync":{"interval_seconds":30}}`, the pointer follows `sync` and then `interval_seconds`. A number like `30` differs from the text `"30"`. See the [ESLint examples](../examples/releases/claims.jsonl).

If the setting disappears instead of changing — `{"sync":{}}` — the result is `missing`, not `changed`: there is no new value to compare. Try the [missing-setting example](../examples/json-missing-setting), which uses the claim above:

```
python -m citedelta audit --before examples/json-missing-setting/before --after examples/json-missing-setting/after --claims examples/json-missing-setting/claims.jsonl --markdown report.md --json report.json
```

The report marks the sync answer `missing`. Next, look for where the setting went — a new file, a renamed key, or a removed feature — and update the answer or point the claim at the new source. A suggested match can be wrong, so check it before trusting it.

**A table with one or more rows**

Use simple Markdown tables with a leading `|` on every line. Leave out `row` for a table with just one data row. To match two columns, use `"row":{"Plan":"Free","Region":"East"}`. Use exact names and text values, leaving out the backticks around code. Keep the column you want to check separate from the columns used to find the row. If there’s no unique match in the new section, CiteDelta asks for review.

## Compare Git commits

Install the command with `python -m pip install -e .` from the CiteDelta folder. In your own repository, commit the docs and claims file before you make the change. For example, if your previous commit has both files, run this after committing the edit.

```sh
citedelta git-audit --repo . --base HEAD~1 --head HEAD --docs docs --claims support/claims.jsonl --markdown report.md
```

CiteDelta reads both commits without switching branches. It uses the claims from the older commit, so deleting a claim in the new commit won’t hide a change. Uncommitted edits stay out of the comparison.

Add `--web-url https://github.com/OWNER/REPO` to link to the two versions on GitHub. Add `--fail-on-impact` to return exit code `2` for answers or links that need review. A completed check normally returns `0`. Input and runtime errors return `1`.

[Back to the README](../README.md) · [Use GitHub Actions](ci.md)
