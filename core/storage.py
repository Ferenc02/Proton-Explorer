
import subprocess
from pathlib import Path


def get_directory_size(path):
    """Calculate allocated disk usage without following symlinks."""

    path = Path(path)

    if not path.is_dir() or path.is_symlink():
        raise ValueError(f"Invalid directory: {path}")

    result = subprocess.run(
        [
            "du",
            "--summarize",
            "--block-size=1",
            "--no-dereference",
            "--one-file-system",
            "--",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )

    return int(result.stdout.split("\t", 1)[0])


def format_size(size):
    """Convert bytes into human-readable binary units."""

    units = ["B", "KiB", "MiB", "GiB", "TiB"]
    size = float(size)

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.2f} {unit}"

        size /= 1024


def get_storage_info(prefix):
    """Calculate prefix and total compatdata disk usage."""

    return {
        "prefix_size": get_directory_size(
            prefix["prefix"]
        ),
        "compatdata_size": get_directory_size(
            prefix["compatdata"]
        ),
    }
