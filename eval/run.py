import difflib
import sys
from pathlib import Path

from eval.cases import CASES
from reviewer import llm
from reviewer.history import search_history
from reviewer.llm import review, write_test
from reviewer.sandbox import run_test


def mark_changes(old, new):
    """Number the new code and mark changed lines, like parser.py does."""
    matcher = difflib.SequenceMatcher(None, old.splitlines(), new.splitlines())
    changed = {n for tag, _, _, start, end in matcher.get_opcodes()
               if tag != "equal" for n in range(start, end)}
    lines = [f"{'>' if i in changed else ' '} {i + 1}: {line}"
             for i, line in enumerate(new.splitlines())]
    return "File: examples/app.py\n" + "\n".join(lines)


def confirmed_by_test(old, new, attempts=3):
    for _ in range(attempts):
        test = write_test(new)
        if run_test(old, test).returncode == 0 and run_test(new, test).returncode == 1:
            return True
    return False


def score(results, column):
    bugs = sum(r[1] for r in results)
    found = sum(r[1] and r[column] for r in results)
    false_alarms = sum(not r[1] and r[column] for r in results)
    return f"found {found}/{bugs} bugs, {false_alarms}/{len(results) - bugs} false alarms"


def evaluate(provider):
    llm.PROVIDER = provider
    print(f"\n=== {llm.MODELS[provider]} ===")
    results, answers = [], []
    for name, (has_bug, old, new) in CASES.items():
        print(f"Running {name}...")
        code = mark_changes(old, new)
        answer = review(code, search_history(code))
        results.append((name, has_bug, "Risk:" in answer, confirmed_by_test(old, new)))
        answers.append(f"## {name}\n\n{answer}\n")

    yes = {True: "yes", False: "no"}
    table = ["| Case | Has a bug? | Review flagged it? | Test confirmed it? |",
             "|---|---|---|---|"]
    table += [f"| {n} | {yes[b]} | {yes[f]} | {yes[c]} |" for n, b, f, c in results]
    summary = f"\nReview: {score(results, 2)}\nTest:   {score(results, 3)}\n"
    report = "\n".join(table) + "\n" + summary
    print("\n" + report)
    Path(f"eval/results_{provider}.md").write_text(report + "\n" + "\n".join(answers), encoding="utf-8")


def main():
    # "python -m eval.run" tests both; add "ollama" or "gemini" to test one.
    for provider in sys.argv[1:] or ["ollama", "gemini"]:
        evaluate(provider)


if __name__ == "__main__":
    main()
