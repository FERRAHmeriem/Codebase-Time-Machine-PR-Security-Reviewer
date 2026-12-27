import subprocess
import tempfile
from pathlib import Path

from reviewer.llm import write_test
from reviewer.parser import changed_lines, git

IMAGE = "bugproof-sandbox"


def run_test(source, test):
    """Run `test` against `source` in a locked-down container."""
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "target.py").write_text(source, encoding="utf-8")
        Path(folder, "test_target.py").write_text(test, encoding="utf-8")
        return subprocess.run(
            ["docker", "run", "--rm", "--network", "none",
             "--memory", "256m", "--cpus", "1", "--pids-limit", "64",
             "--read-only", "--tmpfs", "/tmp:size=16m", "-v", f"{folder}:/work:ro", IMAGE,
             "timeout", "30", "python", "-B", "-m", "pytest",
             "-q", "-p", "no:cacheprovider", "test_target.py"],
            capture_output=True, text=True, encoding="utf-8",
        )


def prove(base="main", attempts=3):
    """A bug is confirmed if a test passes on the old code and fails on the new."""
    confirmed = []
    for path in changed_lines(base):
        try:
            old = git("show", f"{base}:./{path}")
        except subprocess.CalledProcessError:
            print(f"{path}: new file, no old version to compare with.")
            continue
        new = git("show", f"HEAD:./{path}")
        for attempt in range(1, attempts + 1):
            print(f"{path}: writing and running test (attempt {attempt})...")
            test = write_test(new)
            before, after = run_test(old, test), run_test(new, test)
            if before.returncode == 0 and after.returncode == 1:
                print("BUG CONFIRMED. The test passes before the change and fails after it.")
                print(test)
                confirmed.append((path, new, test))
                break
            print(f"  not confirmed (old: {before.returncode}, new: {after.returncode})")
            if before.returncode != 0:
                print((before.stdout + before.stderr)[-600:])
        else:
            print(f"{path}: NOT PROVEN. No test could reproduce a bug. "
                  "Treat the review above as unconfirmed.")
    return confirmed
