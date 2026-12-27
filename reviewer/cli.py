import sys

from reviewer import llm
from reviewer.diff import get_diff
from reviewer.graph import fix
from reviewer.history import search_history
from reviewer.parser import changed_functions
from reviewer.sandbox import prove


def main():
    if len(sys.argv) > 1:
        llm.PROVIDER = sys.argv[1]
    if llm.PROVIDER not in llm.MODELS:
        sys.exit("Use: python -m reviewer.cli [ollama|gemini]")

    diff = get_diff()
    if not diff:
        print("No committed changes compared with main.")
        return
    code = changed_functions() or diff
    print(f"Model: {llm.MODELS[llm.PROVIDER]}")
    print("Searching history...")
    past = search_history(code)
    for commit in past:
        print("  related:", commit.splitlines()[0])
    print("Reviewing...")
    answer = llm.review(code, past)
    confirmed = prove()

    if confirmed:
        print("\nCONFIRMED BY TEST\n" + answer)
        for path, source, test in confirmed:
            fix(path, source, test)
    else:
        # No proof, so do not show the suggested fix.
        print("\nUNCONFIRMED (no test proves it)\n" + answer.split("Fix:")[0])


if __name__ == "__main__":
    main()
