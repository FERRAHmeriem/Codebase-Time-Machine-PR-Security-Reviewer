from reviewer.diff import get_diff
from reviewer.llm import review
from reviewer.parser import changed_functions


def main():
    diff = get_diff()
    if not diff:
        print("No committed changes compared with main.")
        return
    print("Reviewing...")
    context = changed_functions()
    print(review(context or diff))


if __name__ == "__main__":
    main()
