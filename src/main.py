import os
import shutil
from helpers import extract_title, markdown_to_html_node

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

def generate_page(from_path: str, template_path: str, dest_path: str):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    with open(from_path, 'r') as f:
        md_content = f.read()
    with open(template_path, 'r') as f:
        template_content = f.read()
    
    title = extract_title(md_content)
    content = markdown_to_html_node(md_content)

    html_file = template_content.replace("{{ Title }}", title)
    html_file = html_file.replace("{{ Content }}", content.to_html())

    with open(dest_path, 'w') as f:
        f.write(html_file)

def main():
    project_root = os.getcwd()
    static_to_public(project_root)

    from_path = os.path.join(project_root, "content", "index.md")
    template_path = os.path.join(project_root, "template.html")
    dest_path = os.path.join(project_root, "public", "index.html")
    generate_page(from_path, template_path, dest_path)

if __name__ == "__main__":
    main()