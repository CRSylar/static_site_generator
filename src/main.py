import sys

from generate import copy_dir_to_dir, generate_page_recursive


def main():
    basepath = "/"

    if sys.argv[1] != "":
        basepath = sys.argv[1] + "/"

    copy_dir_to_dir("./static", "./docs")
    generate_page_recursive("./content/", "./template.html", "./docs/", basepath)


main()
