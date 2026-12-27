import difflib
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from reviewer.llm import write_fix
from reviewer.sandbox import run_test

MAX_ATTEMPTS = 3


class State(TypedDict):
    code: str
    test: str
    patch: str
    error: str
    attempts: int
    passed: bool


def patch_node(state):
    attempt = state["attempts"] + 1
    print(f"Writing a fix (attempt {attempt})...")
    patch = write_fix(state["code"], state["test"], state["error"])
    return {"patch": patch, "attempts": attempt}


def check_node(state):
    result = run_test(state["patch"], state["test"])
    print("  test passed" if result.returncode == 0 else "  test failed")
    return {"passed": result.returncode == 0,
            "error": (result.stdout + result.stderr)[-1500:]}


def next_step(state):
    if state["passed"] or state["attempts"] >= MAX_ATTEMPTS:
        return END
    return "patch"


def build_graph():
    graph = StateGraph(State)
    graph.add_node("patch", patch_node)
    graph.add_node("check", check_node)
    graph.add_edge(START, "patch")
    graph.add_edge("patch", "check")
    graph.add_conditional_edges("check", next_step, ["patch", END])
    return graph.compile()


def fix(path, code, test):
    final = build_graph().invoke(
        {"code": code, "test": test, "patch": "", "error": "",
         "attempts": 0, "passed": False})
    if not final["passed"]:
        print("No working fix found. Please fix it by hand.")
        return
    print("".join(difflib.unified_diff(
        code.splitlines(True), final["patch"].splitlines(True), path, path)))
    if input("Apply this fix? (y/n) ").strip().lower() == "y":
        Path(path).write_text(final["patch"], encoding="utf-8")
        print("Applied. Check it, then commit it.")
