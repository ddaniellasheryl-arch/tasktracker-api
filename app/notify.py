"""Optional shell hook run when a task is completed."""

import subprocess


def run_hook(command: str) -> str:
    """Run the hook command and return its standard output."""
    return subprocess.check_output(command, shell=True).decode()
