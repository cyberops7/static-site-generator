import os
import shutil
import sys

from markdown import extract_title, markdown_to_html_node


def clean_directory(path) -> None:
    """Delete all contents of the directory without deleting the directory itself."""
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(path)


def copy_static_to_public(src, dst) -> None:
    """Recursively copy all contents from src directory to dst directory."""
    if not os.path.exists(src):
        raise ValueError(f"Source directory {src} does not exist")

    # Ensure destination directory exists
    if not os.path.exists(dst):
        os.makedirs(dst)

    # Iterate over all items in the source directory
    for item in os.listdir(src):
        src_path = os.path.join(src, item)
        dst_path = os.path.join(dst, item)

        if os.path.isfile(src_path):
            print(f"Copying file: {src_path} -> {dst_path}")
            shutil.copy2(src_path, dst_path)
        elif os.path.isdir(src_path):
            print(f"Copying directory: {src_path} -> {dst_path}")
            # Recursively copy the subdirectory
            copy_static_to_public(src_path, dst_path)


def generate_page(basepath, from_path, template_path, dest_path) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, "r") as markdown_file:
        markdown_content = markdown_file.read()
    with open(template_path, "r") as template_file:
        template = template_file.read()
    html_node: ParentNode = markdown_to_html_node(markdown_content)
    title: str = extract_title(markdown_content)
    html_page: str = template.replace("{{ Title }}", title)
    html_page = html_page.replace("{{ Content }}", html_node.to_html())
    html_page = html_page.replace("href=\"/", f"href=\"{basepath}")
    html_page = html_page.replace("src=\"/", f"src=\"{basepath}")

    dest_directory = os.path.dirname(dest_path)
    if dest_directory and not os.path.exists(dest_directory):
        os.makedirs(dest_directory, exist_ok=True)
    with open(dest_path, "w") as dest_file:
        dest_file.write(html_page)


def generate_pages_recursive(basepath, dir_path_content, template_path, dest_dir_path) -> None:
    """Recursively generate HTML pages from all markdown files in dir_path_content."""
    if not os.path.exists(dir_path_content):
        raise ValueError(f"Source directory {dir_path_content} does not exist")

    for item in os.listdir(dir_path_content):
        src_path = os.path.join(dir_path_content, item)

        if os.path.isfile(src_path):
            # Only process markdown files
            if item.endswith('.md'):
                # Calculate destination path
                relative_path = os.path.relpath(src_path, dir_path_content)
                dest_path = os.path.join(dest_dir_path, relative_path.replace('.md', '.html'))

                # Generate the page
                generate_page(basepath, src_path, template_path, dest_path)

        elif os.path.isdir(src_path):
            # Recursively process subdirectories
            relative_dir = os.path.relpath(src_path, dir_path_content)
            new_dest_dir = os.path.join(dest_dir_path, relative_dir)
            generate_pages_recursive(basepath, src_path, template_path, new_dest_dir)


def main() -> None:
    # Set basepath
    if len(sys.argv) > 1:
        basepath: str = sys.argv[1]
    else:
        basepath = "/"
    
    # Define source and destination directories
    content_dir = "content"
    public_dir = "docs"
    static_dir = "static"
    template_path = "template.html"
    

    # Clean the public directory
    print(f"Cleaning {public_dir} directory...")
    clean_directory(public_dir)

    # Copy static to public
    print(f"Copying files from {static_dir} to {public_dir}...")
    copy_static_to_public(static_dir, public_dir)

    print("Copy complete!")

    # Create HTML files
    print("Rendering HTML files from markdown...")
    generate_pages_recursive(basepath, content_dir, template_path, public_dir)
    print("Rendering complete!")


if __name__ == "__main__":
    main()
