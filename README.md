# Bugproof

An AI code reviewer that doesn't trust its own opinion: it **proves** a bug with a test before suggesting a fix.

It runs locally and for free with Ollama and Docker.

## How it works

```mermaid
flowchart TD
    A[Changes on a branch] --> B[Find changed functions with AST]
    B --> C[Search similar past commits]
    C --> D[AI review]
    D --> E[Write a test and run it in Docker]
    E --> F{Passes on old code, fails on new?}
    F -- No, after 3 tries --> G[Not proven]
    F -- Yes --> H[Write a fix]
    H --> I{Test passes?}
    I -- No, max 3 tries --> H
    I -- Yes --> J[Human approves the fix]
    I -- Still failing --> K[Fix by hand]
```

## Demo

```
Searching history...
  related: Fix SQL injection in find_order
  related: Add order lookup
Reviewing...
examples/auth.py: writing and running test (attempt 1)...
  not confirmed (old: 1, new: 1)
examples/auth.py: writing and running test (attempt 2)...
BUG CONFIRMED. The test passes before the change and fails after it.
Writing a fix (attempt 1)...
  test passed
Apply this fix? (y/n)
```

(Shortened output.) The first test was broken, so it was rejected. The second one proved the bug.

## On a pull request

![Comment posted by Bugproof on a pull request](image.png)

Only bugs proven by a test are posted, after you approve them. Install the [GitHub CLI](https://cli.github.com) and run `gh auth login` once. Then, from a pushed branch with an open pull request:

```bash
python -m reviewer.github
```

## Results

10 small SQL injection cases (5 buggy, 5 safe), one run, `qwen3.5:4b` on a GTX 1650.

| Method | Bugs found | False alarms |
|---|---|---|
| AI review alone | 5/5 | 5/5 |
| Proof by test | 4/5 | 0/5 |

The AI review flagged every case, including all the safe ones (3 wrongly claimed SQL injection, 2 were style or performance comments). Proof by test flagged no safe case, but missed one bug.

## Setup

You need Python, Git, Docker and [Ollama](https://ollama.com).

```bash
ollama pull qwen3.5:4b
ollama pull nomic-embed-text
python -m venv .venv
source .venv/Scripts/activate   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
docker build -t bugproof-sandbox .
```

## Usage

Commit your changes on a branch, then compare it with `main`:

```bash
python -m reviewer.cli
```

Run the evaluation:

```bash
python -m eval.run
```

## Safety

Tests run in a container with no network, a read-only file system and limits on memory, CPU, processes and time. A human approves every fix.

## Limitations

- It runs from the command line, not automatically when a pull request opens.
- Proof by test is designed for SQL injection in Python.
- It tests one file at a time, and the file must run on its own.
- New files are not proven, because there is no old version to compare with.
- "Not proven" does not mean the code is safe.
- A passing test does not guarantee that a fix keeps normal behavior.

## Roadmap

- [x] Review a diff from the command line
- [x] Parse changed functions with AST
- [x] Search Git history with embeddings
- [x] Generate tests and run them in Docker
- [x] Patch and retry loop with LangGraph
- [x] Measure bugs found and false alarms
- [x] Comment on GitHub pull requests
- [ ] Run automatically with webhooks
- [ ] Support more bug types