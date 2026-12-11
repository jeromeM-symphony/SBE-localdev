import os
import re
import subprocess

from utils import die, is_git_repo


def register(subparsers) -> None:
    """Register the `sbe git` command group."""
    git_parser = subparsers.add_parser("git", help="Git utilities.")
    git_subparsers = git_parser.add_subparsers(dest="git_command", metavar="<subcommand>")
    git_subparsers.required = True

    git_subparsers.add_parser("fetch", help="Run git fetch -p in the current directory.")

    # remote sub-group
    remote_parser = git_subparsers.add_parser("remote", help="Git remote utilities.")
    remote_subparsers = remote_parser.add_subparsers(dest="remote_command", metavar="<subcommand>")
    remote_subparsers.required = True

    add_parser = remote_subparsers.add_parser(
        "add",
        help="Add the upstream remote if it does not already exist.",
    )
    add_parser.add_argument(
        "-remote",
        default="SymphonyOSF",
        metavar="OWNER",
        help="GitHub owner to use as upstream (default: SymphonyOSF).",
    )


def handle(args) -> None:
    """Dispatch `sbe git <subcommand>`."""
    if args.git_command == "fetch":
        _fetch()
    elif args.git_command == "remote":
        if args.remote_command == "add":
            _remote_add(args.remote)


def _fetch() -> None:
    if not is_git_repo():
        die(f"'{os.getcwd()}' is not a git repository.")
    subprocess.run(["git", "fetch", "-p"], check=True)


def _remote_add(owner: str) -> None:
    if not is_git_repo():
        die(f"'{os.getcwd()}' is not a git repository.")

    # Check if upstream already exists
    result = subprocess.run(
        ["git", "remote", "get-url", "upstream"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if result.returncode == 0:
        print(f"[sym] upstream already exists: {result.stdout.strip()}")
        return

    # Get the origin URL and swap the owner
    origin = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if origin.returncode != 0:
        die("No 'origin' remote found. Cannot derive upstream URL.")

    origin_url = origin.stdout.strip()

    # Replace the owner segment in both HTTPS and SSH URL formats:
    #   https://github.com/<owner>/<repo>.git
    #   git@github.com:<owner>/<repo>.git
    upstream_url = re.sub(
        r"(github\.com[:/])([^/]+)(/)",
        rf"\g<1>{owner}\3",
        origin_url,
    )

    if upstream_url == origin_url:
        die(f"Could not derive upstream URL from origin: {origin_url}")

    subprocess.run(["git", "remote", "add", "upstream", upstream_url], check=True)
    print(f"[sym] upstream added: {upstream_url}")
