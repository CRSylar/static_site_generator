from generate import copy_dir_to_dir, generate_page_recursive


def main():
    copy_dir_to_dir("./static", "./public")
    generate_page_recursive("./content/", "./template.html", "./public/")


main()
