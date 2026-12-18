from functions.get_files_info import get_files_info


def show(label: str, result: str, indent: str) -> None:
    print(label)
    for line in result.splitlines():
        print(f"{indent}{line}")
    print()


def main():
    show("Result for current directory:", get_files_info("calculator", "."), "  ")
    show("Result for 'pkg' directory:", get_files_info("calculator", "pkg"), "  ")
    show("Result for '/bin' directory:", get_files_info("calculator", "/bin"), "    ")
    show("Result for '../' directory:", get_files_info("calculator", "../"), "    ")


if __name__ == "__main__":
    main()
