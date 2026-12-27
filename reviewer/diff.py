import subprocess


def get_diff(base="main"):
    """Return what the current branch changed compared with `base`."""
    result = subprocess.run(
        ["git", "diff", f"{base}...HEAD"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    return result.stdout
