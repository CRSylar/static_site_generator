
from generate import copy_dir_to_dir, generate_page


def main():
    copy_dir_to_dir("./static", "./public")
    generate_page("./content/index.md", "./template.html", "./public/index.html")


main()
