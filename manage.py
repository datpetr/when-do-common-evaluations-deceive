"""Project entry point.

    uv run manage.py                 # menu: arrows to move, Enter to run, q to quit
    uv run manage.py <command> ...   # run one command; extra arguments go to it

A command is any scripts/<name>.py that defines DESCRIPTION and run(args).
"""
import importlib
import os
import shlex
import sys
import termios
import tty
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))


def commands():
    return {p.stem: importlib.import_module(f"scripts.{p.stem}") for p in sorted((ROOT / "scripts").glob("[!_]*.py"))}


def pick(rows):
    """Arrow-key menu over (name, description) rows; returns the chosen index or None."""
    i, fd = 0, sys.stdin.fileno()
    old = termios.tcgetattr(fd)

    def draw(first=False):
        if not first:
            sys.stdout.write(f"\033[{len(rows)}A")
        for j, (name, desc) in enumerate(rows):
            on = "\033[7m" if j == i else ""
            sys.stdout.write(f"\r\033[2K{on} {name:<8} {desc} \033[0m\n")
        sys.stdout.flush()

    try:
        tty.setcbreak(fd)
        draw(True)
        while True:
            key = os.read(fd, 3).decode(errors="ignore")  # raw read: an arrow arrives as the 3 bytes ESC [ A/B, a bare Esc as 1
            if key == "\x1b[A":
                i = (i - 1) % len(rows)
            elif key == "\x1b[B":
                i = (i + 1) % len(rows)
            elif key in ("\r", "\n"):
                return i
            elif key in ("q", "\x1b", "\x04"):
                return None
            draw()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def main():
    cmds = commands()
    if len(sys.argv) > 1:
        if sys.argv[1] not in cmds:
            sys.exit(f"unknown command '{sys.argv[1]}', run without arguments to see the menu")
        return cmds[sys.argv[1]].run(sys.argv[2:])
    print("What do you want to run?  (up/down, Enter to run, q to quit)\n")
    names = list(cmds)
    if not sys.stdin.isatty():
        return print("\n".join(f"  {n:<8} {cmds[n].DESCRIPTION}" for n in names))
    try:
        choice = pick([(n, cmds[n].DESCRIPTION) for n in names])
        if choice is None:
            return
        args = shlex.split(input(f"\nArguments for '{names[choice]}' (optional): "))
    except (EOFError, KeyboardInterrupt):
        return
    cmds[names[choice]].run(args)


if __name__ == "__main__":
    main()
