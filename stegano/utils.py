import os
from pathlib import Path

def get_image_files(directory: str) -> list:
    """Return list of (full_path, filename) for image files in the directory"""
    image_files = []
    for f in Path(directory).iterdir():
        if f.is_file() and f.suffix.lower() in ['.png', '.bmp', '.tiff', '.jpg', '.jpeg']:
            image_files.append((str(f), f.name))
    return image_files

def prepare_output_path(original_path: str, output_dir: str, prefix: str = "coded") -> str:
    """Generate output path for encoded images"""
    orig_name = Path(original_path).stem
    return os.path.join(output_dir, f"{orig_name}_{prefix}.png")