#!/usr/bin/env python3
"""A terminal that explains errors automatically. Keep next to explain_all.py."""
import os
import subprocess
import sys

from explain_all import ask_ai, explain


def run(command):
    # Only errors (stderr) are captured; normal output and input() work as usual
    process = subprocess.Popen(
        command, shell=True, stderr=subprocess.PIPE, text=True,
        errors="replace", env={**os.environ, "LC_ALL": "C"})
    errors = []
    for line in process.stderr:
        print(line, end="", file=sys.stderr, flush=True)
        errors = (errors + [line])[-60:]
    if process.wait() == 0 or not errors:
        return

    print("-" * 40)
    print("Explanation of the error:")
    found = []
    for line in errors:
        result = explain(line)
        if result and result not in found:
            found.append(result)
    for problem, hint in found:
        print(f"* {problem}\n  Hint: {hint}")
    if not found:
        ask_ai("".join(errors))
    print("-" * 40)


def main():
    print("Error explainer is on. Type 'exit' to leave.")
    while True:
        try:
            command = input(f"{os.getcwd()}> ").strip()
            if command == "exit":
                break
            if command == "cd" or command.startswith("cd "):
                path = command[2:].strip().strip('"') or "~"
                os.chdir(os.path.expanduser(path))
            elif command:
                run(command)
        except KeyboardInterrupt:
            print()
        except EOFError:
            break
        except OSError as error:
            print(error)


if __name__ == "__main__":
    main()
