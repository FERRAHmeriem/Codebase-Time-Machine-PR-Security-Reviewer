from reviewer.diff import get_diff
from reviewer.graph import fix
from reviewer.history import search_history
from reviewer.llm import review
from reviewer.parser import changed_functions
from reviewer.sandbox import prove


def main():
    diff = get_diff()
    if not diff:
        print("No committed changes compared with main.")
        return
    code = changed_functions() or diff
    print("Searching history...")
    past = search_history(code)
    for commit in past:
        print("  related:", commit.splitlines()[0])
    print("Reviewing...")
    print(review(code, past))
    for path, code, test in prove():
        fix(path, code, test)


if __name__ == "__main__":
    main()
