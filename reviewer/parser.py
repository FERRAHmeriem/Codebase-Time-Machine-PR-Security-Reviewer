import ast
import re
import subprocess


def git(*args):
    return subprocess.run(
        ["git", *args],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout


def changed_lines(base="main"):
    """Return {file: set of changed line numbers} for Python files."""
    diff = git("diff", "-U0", "--relative", f"{base}...HEAD", "--", "*.py")
    changes, path = {}, None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@") and path:
            match = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start = int(match.group(1))
            count = int(match.group(2) or 1)
            changes.setdefault(path, set()).update(range(start, start + max(count, 1)))
    return changes


def changed_functions(base="main"):
    """Return each changed function, with line numbers. '>' marks a changed line."""
    blocks = []
    for path, lines in changed_lines(base).items():
        source = git("show", f"HEAD:./{path}")
        code = source.splitlines()
        for node in ast.walk(ast.parse(source)):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            span = range(node.lineno, node.end_lineno + 1)
            if lines.intersection(span):
                numbered = "\n".join(
                    f"{'>' if n in lines else ' '} {n}: {code[n - 1]}" for n in span
                )
                blocks.append(f"File: {path}\n{numbered}")
    return "\n\n".join(blocks)
