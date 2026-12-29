"""Optional hook run when a task is completed."""

import shlex
import subprocess


def run_hook(command: str) -> str:
    """Run the hook command (no shell) and return its standard output."""
    args = shlex.split(command)
    return subprocess.check_output(command, shell=True).decode()
