import os

OUTPUT_FILE = "structure.md"
EXCLUDE_FOLDERS = {".venv", ".git", ".vscode", "__pycache__"}  # Add more if needed

def generate_structure(root_path, indent=""):
    lines = []
    for item in sorted(os.listdir(root_path)):
        full_path = os.path.join(root_path, item)

        # Skip excluded folders
        if os.path.isdir(full_path) and item in EXCLUDE_FOLDERS:
            continue

        # If directory -> print and recurse
        if os.path.isdir(full_path):
            lines.append(f"{indent}- **{item}/**")
            lines.extend(generate_structure(full_path, indent + "    "))

        # If python file -> print file only
        elif item.endswith(".py"):
            lines.append(f"{indent}- {item}")

    return lines


if __name__ == "__main__":
    project_root = "."  # current folder; change if needed

    structure_lines = [
        f"# Python Project Structure",
        f"Root: `{os.path.abspath(project_root)}`",
        "",
    ]
    structure_lines.extend(generate_structure(project_root))

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(structure_lines))

    print(f"✔ Structure exported to {OUTPUT_FILE}")
