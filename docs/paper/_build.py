"""Build the Word document with the same settings as the shell entry point."""

from pathlib import Path
import subprocess

if __name__ == "__main__":
    subprocess.run(["sh", str(Path(__file__).with_name("build.sh").resolve())], check=True)
