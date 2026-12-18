from functions.run_python_file import run_python_file


def main():
    cases = [
        ("main.py", None),
        ("main.py", ["3 + 5"]),
        ("tests.py", None),
        ("../main.py", None),
        ("nonexistent.py", None),
        ("lorem.txt", None),
    ]
    for path, args in cases:
        print(f'Result for "{path}" with args {args}:')
        print(run_python_file("calculator", path, args))
        print()


if __name__ == "__main__":
    main()
