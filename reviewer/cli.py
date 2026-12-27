from reviewer.diff import get_diff
from reviewer.llm import review


def main():
    diff = get_diff()
    if not diff:
        print("No committed changes compared with main.")
        return
    print("Reviewing...")
    print(review(diff))


if __name__ == "__main__":
    main()
