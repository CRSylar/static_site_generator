import os
import shutil

from markdown import extract_title, markdown_to_html_node


def copy_dir_to_dir(src: str, dest: str):
    if len(src) == 0 or len(dest) == 0:
        raise ValueError("source and destination directories must be both set")
    if os.path.exists(dest):
        shutil.rmtree(dest)
    if os.path.isfile(src):
        _ = shutil.copy(src, dest)
        return
    os.mkdir(dest)
    files = os.listdir(src)
    for f in files:
        new_src = os.path.join(src, f)
        if os.path.isfile(f):
            _ = shutil.copy(new_src, dest)
        else:
            new_dest = os.path.join(dest, f)
            os.mkdir(new_dest)
            copy_dir_to_dir(new_src, new_dest)


def generate_page(from_path: str, template_path: str, dest_path: str, base_path: str):
    print(
        f"Generating page from: {from_path} to {dest_path} using template: {template_path}"
    )

    with open(from_path) as src_file:
        src = src_file.read()
        with open(template_path) as template_file:
            template = template_file.read()
            node = markdown_to_html_node(src)
            html = node.to_html()
            title = extract_title(src)
            template = template.replace("{{ Title }}", title)
            template = template.replace("{{ Content }}", html)
            template = template.replace('href="/"', f'href="{base_path}"')
            template = template.replace('src="/"', f'src="{base_path}"')
            if not os.path.exists(dest_path):
                os.makedirs(os.path.dirname(dest_path), 511, True)
            with open(dest_path, "+a") as dest_fd:
                _ = dest_fd.write(template)


def generate_page_recursive(
    dir_path_content: str, template_path: str, dest_dir_path: str, base_path: str
):
    if not os.path.isdir(dir_path_content):
        raise ValueError(f"source is not a directory: {dir_path_content}")
    files = os.listdir(dir_path_content)
    print(f"files:{files}")
    for file in files:
        path = os.path.join(dir_path_content, file)
        dest_path = os.path.join(dest_dir_path, file)
        print(f"source{path}, dest{dest_path}")
        if os.path.isfile(path):
            dest_path = dest_path.replace(".md", ".html")
            generate_page(path, template_path, dest_path, base_path)
            continue
        generate_page_recursive(path, template_path, dest_path, base_path)
