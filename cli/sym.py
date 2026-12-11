#!/usr/bin/env python3
"""
sym — Symphony Backend Ecosystem CLI.

Usage:
    sym git fetch
"""

import argparse

from commands import git


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sym",
        description="Symphony Backend Ecosystem CLI.",
    )
    subparsers = parser.add_subparsers(dest="group", metavar="<command>")
    subparsers.required = True

    git.register(subparsers)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.group == "git":
        git.handle(args)


if __name__ == "__main__":
    main()
