"""Post proven bugs as inline comments on the current branch's pull request."""
import difflib
import json
import subprocess
import sys

from reviewer.graph import build_graph
from reviewer.parser import changed_lines, git
from reviewer.sandbox import prove

FENCE = "`" * 3


def gh(*args, data=None):
    """Run the GitHub CLI, which keeps your login safe for you."""
    result = subprocess.run(
        ["gh", *args], input=data,
        capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode != 0:
        sys.exit("GitHub error: " + result.stderr + result.stdout)
    return result.stdout


def make_comment(path, code, test):
    """Build the comment text, with a tested fix if the model finds one."""
    final = build_graph().invoke(
        {"code": code, "test": test, "patch": "", "error": "",
         "attempts": 0, "passed": False})
    body = ("**Bug confirmed by a test** (it passes on the old code and fails here).\n\n"
            f"{FENCE}python\n{test}{FENCE}\n")
    if final["passed"]:
        patch = "".join(difflib.unified_diff(
            code.splitlines(True), final["patch"].splitlines(True), path, path))
        body += ("\n**Suggested fix** (passes this test, please review it):\n\n"
                 f"{FENCE}diff\n{patch}{FENCE}\n")
    else:
        body += "\nNo working fix was found.\n"
    return body


def main():
    pr = json.loads(gh("pr", "view", "--json", "number,headRefOid"))
    if pr["headRefOid"] != git("rev-parse", "HEAD").strip():
        sys.exit("Your branch and the pull request differ. Run git push first.")

    confirmed = prove()
    if not confirmed:
        print("No proven bug, so nothing was posted.")
        return

    lines = changed_lines()
    for path, code, test in confirmed:
        comment = {"body": make_comment(path, code, test), "commit_id": pr["headRefOid"],
                   "path": path, "line": min(lines[path]), "side": "RIGHT"}
        print(f"\n--- Comment on {path}, line {comment['line']} ---\n{comment['body']}")
        if input("Post this comment on GitHub? (y/n) ").strip().lower() == "y":
            gh("api", f"repos/{{owner}}/{{repo}}/pulls/{pr['number']}/comments",
               "--input", "-", data=json.dumps(comment))
            print("Posted.")


if __name__ == "__main__":
    main()