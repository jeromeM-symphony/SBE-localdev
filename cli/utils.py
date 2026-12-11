import subprocess
import sys


def die(msg: str) -> None:
    print(f"[sym] error: {msg}", file=sys.stderr)
    sys.exit(1)


def is_git_repo() -> bool:
    result = subprocess.run(
        ["git", "rev-parse", "--git-dir"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0
