# Publishing a release

For a release, open a pull request that bumps the version in `pyproject.toml` and adds a new file here named after the tag. For example, version `0.3.0` needs `releases/v0.3.0.md`. Update the version examples in the bug form and GitHub Actions guide too.

Explain what changed in everyday language. Thank contributors by name and link their pull requests. Include a short example people can try.

GitHub checks the change on Windows and Linux and tests the package. Pull requests never publish. After the release change reaches `main` and passes the checks again, GitHub publishes the notes and package, then downloads the file to verify it. Ordinary merges leave the latest release alone.

If publishing fails, check the workflow log and existing tags and releases before retrying. Never replace an existing tag.
