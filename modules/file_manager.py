import os
import shutil

class FileManager:
    def __init__(self, base_path=os.path.expanduser("~")):
        """
        Default base path is the user's home directory.
        """
        self.base_path = base_path

    def list_files(self, directory="."):
        """List all files in a directory."""
        try:
            dir_path = os.path.join(self.base_path, directory)
            return os.listdir(dir_path)
        except Exception as e:
            return f"Error listing files: {e}"

    def read_file(self, filename):
        """Read contents of a file."""
        try:
            file_path = os.path.join(self.base_path, filename)
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {e}"

    def write_file(self, filename, content):
        """Write content to a file (creates if not exists)."""
        try:
            file_path = os.path.join(self.base_path, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"File '{filename}' written successfully."
        except Exception as e:
            return f"Error writing file: {e}"

    def delete_file(self, filename):
        """Delete a file."""
        try:
            file_path = os.path.join(self.base_path, filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                return f"File '{filename}' deleted successfully."
            return "File does not exist."
        except Exception as e:
            return f"Error deleting file: {e}"

    def move_file(self, src, dest):
        """Move a file from src to dest."""
        try:
            src_path = os.path.join(self.base_path, src)
            dest_path = os.path.join(self.base_path, dest)
            shutil.move(src_path, dest_path)
            return f"File moved from {src} to {dest}"
        except Exception as e:
            return f"Error moving file: {e}"

from pathlib import Path
import platform
import subprocess

def list_files(path: str = None):
    """List files in a directory (default: Desktop)."""
    if not path or path.lower() == "desktop":
        p = Path.home() / "Desktop"
    else:
        p = Path(path)
    if not p.exists():
        return f"Path not found: {p}"
    items = [f.name for f in p.iterdir()]
    if not items:
        return f"No items in {p}"
    return "Items:\n" + "\n".join(sorted(items))

def open_file(filepath: str):
    p = Path(filepath)
    if not p.exists():
        return f"File not found: {filepath}"
    try:
        if platform.system() == "Windows":
            os.startfile(str(p))
        elif platform.system() == "Darwin":
            subprocess.run(["open", str(p)])
        else:
            subprocess.run(["xdg-open", str(p)])
        return f"Opened {p.name}"
    except Exception as e:
        return f"Failed to open file: {e}"

def delete_file(filepath: str):
    p = Path(filepath)
    if not p.exists():
        return f"File not found: {filepath}"
    try:
        p.unlink()
        return f"Deleted {p.name}"
    except Exception as e:
        return f"Failed to delete: {e}"

def organize_by_extension(folder: str = None, destination: str = None):
    if not folder:
        folder = Path.home() / "Desktop"
    else:
        folder = Path(folder)
    if not destination:
        destination = folder / "organized_by_ext"
    else:
        destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    moved = []
    for f in folder.iterdir():
        if f.is_file():
            ext = f.suffix.lower().lstrip('.') or "no_ext"
            dest_dir = destination / ext
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(dest_dir / f.name))
            moved.append(f"{f.name} -> {ext}/")
    if not moved:
        return f"No files to organize in {folder}"
    return "Organized files:\n" + "\n".join(moved)
