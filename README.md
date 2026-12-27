# PR Time Machine

An AI agent that reviews pull requests, learns from your Git history, and tries to prove each bug with a test.

> **Status:** in development. The features below are the plan. The roadmap shows what works today.

## Why

A normal AI review can sound confident and still be wrong, and it doesn't know what broke in your project before. PR Time Machine searches past commits and tests its findings before reporting them.

## How it works

```mermaid
flowchart TD
    A[Code change] --> B[Find changed functions with AST]
    B --> C[Search similar past commits]
    C --> D[Review with AI model]
    D --> E[Write test and run it in Docker]
    E --> F[Propose patch]
    F --> G{Tests pass?}
    G -- No, max 3 tries --> F
    G -- Yes --> H[Report to a human]
    G -- Still failing --> H
```

## Example

This code is open to SQL injection:

```python
query = "SELECT * FROM users WHERE name = '" + username + "'"
cursor.execute(query)
```

The agent aims to reproduce the problem with a test and suggest this fix:

```python
cursor.execute("SELECT * FROM users WHERE name = ?", (username,))
```

## Tech stack

Python, `ast`, GitPython, Chroma, LangGraph, Docker, pytest, FastAPI and the GitHub API.

## Project structure

```
reviewer/
  cli.py        # start point
  diff.py       # reads the change
  parser.py     # finds changed functions
  history.py    # searches old commits
  llm.py        # talks to the AI model
  sandbox.py    # runs tests in Docker
  graph.py      # connects the steps
  github.py     # posts PR comments
examples/       # buggy code for practice
tests/          # tests for the agent
```

## Roadmap

- Review a diff from the command line
- Parse changed functions with AST
- Search Git history with embeddings
- Generate tests and run them in Docker
- Patch and retry loop with LangGraph
- Comment on GitHub pull requests
- Measure bugs found and false alarms

## Safety

Tests run in a container with no network access, a non-root user, and limits on time, memory and CPU. API keys never go inside the container. PR content is treated as untrusted data. A human approves every fix.

Docker lowers the risk but doesn't remove it, so use the agent only on code you trust for now.

## Results
10 small SQL injection cases, one run, qwen3.5:4b on a GTX 1650.

| Method | Bugs found | False alarms |
|---|---|---|
| AI review alone | 5/5 | 5/5 (3 claimed SQL injection) |
| Proof by test | 4/5 | 0/5 |
