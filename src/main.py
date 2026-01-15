import os
import shutil
import sys
from helpers import extract_title, markdown_to_html_node
from helpers import text_to_textnodes

def copy_files(source: str, destination: str):
    source_entries = os.listdir(source)
    for entry in source_entries:
        src_path = os.path.join(source, entry)
        dst_path = os.path.join(destination, entry)
        if os.path.isfile(src_path):
            shutil.copy(src_path, dst_path)
            print(f"Copy {src_path} -> {dst_path}")
        else:
            os.mkdir(dst_path)
            copy_files(src_path, dst_path)

def static_to_public(root: str):
    if os.path.exists(os.path.join(root, "public")):
        shutil.rmtree(os.path.join(root, "public"))
    os.mkdir(os.path.join(root, "public"))

    copy_files(os.path.join(root, "static"), os.path.join(root, "public"))

def generate_page(from_path: str, template_path: str, dest_path: str, basepath: str):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path, 'r') as f:
        md_content = f.read()
    with open(template_path, 'r') as f:
        template_content = f.read()
    
    title = extract_title(md_content)
    content = markdown_to_html_node(md_content)

    html_file = template_content.replace("{{ Title }}", title)
    html_file = html_file.replace("{{ Content }}", content.to_html())
    html_file = html_file.replace('href="/', f'href="{basepath}')
    html_file = html_file.replace('src="/', f'src="{basepath}')

    if not os.path.exists(os.path.dirname(dest_path)):
        os.makedirs(os.path.dirname(dest_path))

    with open(dest_path, 'w') as f:
        f.write(html_file)

def generate_pages_recursive(dir_path_content: str, template_path: str, dest_dir_path: str, basepath: str):
    
    path_items = os.listdir(dir_path_content)
    for item in path_items:
        from_path = os.path.join(dir_path_content, item)
        dest_path = os.path.join(dest_dir_path, item)
        if os.path.isfile(from_path):
            generate_page(from_path, template_path, os.path.join(os.path.dirname(dest_path), "index.html"), basepath)
        else:
            generate_pages_recursive(from_path, template_path, dest_path, basepath)

def main():
    basepath = sys.argv[0] if not sys.argv[0] == "" else "/"
    project_root = os.getcwd()
    static_to_public(project_root)

    dir_path_content = os.path.join(project_root, "content")
    template_path = os.path.join(project_root, "template.html")
    dest_dir_path = os.path.join(project_root, "docs")
    generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath)   

if __name__ == "__main__":
    main()