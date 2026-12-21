# Optional help with edited sentences

The default check sends a changed section to you for review. Sometimes the author just reworded a sentence. The optional `hybrid` mode uses local models to look for passages that still support the answer or say something different.

From the project folder, run these commands in a Python 3.11 environment.

```sh
python -m pip install -c benchmarks/constraints.txt -e ".[models]"
python -m citedelta audit --before examples/fieldguide/before --after examples/fieldguide/after --claims examples/fieldguide/claims.jsonl --engine hybrid --markdown report.md --json report.json
```

The first run downloads the models it needs from Hugging Face. Later runs can use the cache with `HF_HUB_OFFLINE=1`. We tested this on an x86-64 CPU. The audit processes the text locally.

## How it decides

1. CiteDelta looks for relevant passages in the same section. If the section disappeared, it looks for possible replacements in the same folder and its subfolders.
2. It combines word matches with suggestions from [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). A [second model](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L-6-v2) sorts up to 16 candidates.
3. [DeBERTa](https://huggingface.co/cross-encoder/nli-deberta-v3-small) checks whether the original quote and the new passages support the claim. CiteDelta also checks numbers and words marked as code.
4. If passages disagree, get cut short or exceed the amount it can check, CiteDelta asks for review. Suggested sources for a missing section always need a person to check them.

Models can make mistakes. Read the [test results and limitations](evaluation.md) before relying on a result.

## Ask for a draft

This separate command sends the selected claim and the current passages to a chat service you choose. Use only a service you trust with that text. A hosted service may charge for the request. Set `CITEDELTA_API_KEY` only if the service requires it.

With a compatible local server running, replace `YOUR_LOCAL_MODEL` with its model name. Use the `report.json` from the example above.

```sh
citedelta draft --report report.json --id backups --endpoint http://localhost:11434/v1/chat/completions --model YOUR_LOCAL_MODEL
```

The service must return a draft and an exact quote from the supplied evidence. CiteDelta checks the quote and the surrounding passages locally. If those checks fail, the command exits with code `1`. A successful draft prints to the terminal for you to review. It never edits or publishes an answer.

The tests use a local stand-in for the chat service. Draft quality depends on the model and is outside the benchmark.
