import os
import shutil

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
    

def main():
    project_root = os.getcwd()
    static_to_public(project_root)

if __name__ == "__main__":
    main()