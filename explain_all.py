#!/usr/bin/env python3
"""Explain errors from any language or tool.

  python explain_all.py python app.py       (runs the command)
  python explain_all.py g++ main.cpp
  node server.js 2>&1 | python explain_all.py   (reads piped output)

Set ANTHROPIC_API_KEY to let an AI explain errors that no rule matches.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request

# (pattern, meaning, hint). Add your own lines here.
RULES = [
    # C and C++
    (r"'(.+?)' was not declared|use of undeclared identifier '(.+?)'",
     "'{0}' is used but was never declared.", "Check spelling, declare it, or add the #include."),
    (r"expected (?:',' or )?';'", "A semicolon is missing.", "Check this line and the one above."),
    (r"invalid conversion from '(.+?)' to '(.+?)'", "Wrong type: got '{0}', need '{1}'.",
     "Change the value or the variable's type."),
    (r"undefined reference to [`'](.+?)'", "The code for '{0}' was not found.",
     "Write the function, or compile the file that has it."),
    (r"assignment of read-only", "You are changing a const value.", "Remove const, or do not assign to it."),
    (r"redeclaration of '(.+?)'", "'{0}' is declared twice.", "Do not declare it again."),
    (r"has no member named '(.+?)'", "This object has nothing called '{0}'.", "Check the spelling and the class."),
    # Python
    (r"NameError: name '(.+?)' is not defined", "Python does not know '{0}'.",
     "Check spelling, or create or import it first."),
    (r"IndentationError", "The spaces at the start of a line are wrong.", "Use 4 spaces per level."),
    (r"ModuleNotFoundError: No module named '(.+?)'", "The package '{0}' was not found.",
     "Check the name, or install it with pip."),
    # JavaScript, Node, Express
    (r"ReferenceError: (\S+) is not defined", "'{0}' does not exist here.",
     "Declare or import it before using it."),
    (r"Cannot read propert(?:y|ies) .*?of (undefined|null)", "You are reading a property of {0}.",
     "Check that the object has a value first."),
    (r"Cannot find module '(.+?)'", "Node cannot find '{0}'.", "Check the path, or run npm install."),
    (r"EADDRINUSE.*?:(\d+)\b", "Port {0} is already in use.", "Stop the other program or change the port."),
    # Java
    (r"error: cannot find symbol", "Java does not know a name you used.", "Check spelling and imports."),
    (r"NullPointerException", "You used an object that is null.", "Create it before using it."),
    # PHP
    (r"Undefined variable:? \$(\w+)", "${0} has no value yet.", "Assign it before using it."),
    # Rust
    (r"error\[E0382\]", "You used a value after it was moved.", "Borrow it with &, or clone it."),
    # Bash
    (r"(?:line \d+: |bash: )(.+?): command not found", "The command '{0}' was not found.",
     "Check spelling, or install it."),
    # Flutter, Dart
    (r"A RenderFlex overflowed", "Widgets do not fit on the screen.",
     "Use Expanded, Flexible or a scroll view."),
    # MongoDB, MySQL
    (r"ECONNREFUSED", "Nothing accepted the connection.", "Check the server is running, and the host and port."),
    (r"E11000 duplicate key", "That unique value already exists in MongoDB.", "Use a different value."),
    (r"ERROR 1064", "MySQL found a syntax mistake.", "Look at the text after 'near'."),
    (r"ERROR 1045", "MySQL refused the login.", "Check the username and password."),
]


def explain(line):
    for pattern, meaning, hint in RULES:
        match = re.search(pattern, line)
        if match:
            groups = [g for g in match.groups() if g is not None]
            return meaning.format(*groups), hint
    return None


def ask_ai(output):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        print("\nNo rule matched. Set ANTHROPIC_API_KEY to get an AI explanation.")
        return
    body = {
        "model": "claude-haiku-5-5",
        "max_tokens": 500,
        "messages": [{"role": "user", "content":
            "Explain this error in simple English: what is wrong, where, and one hint. "
            "Plain text, under 100 words. If there is no error, say so.\n\n" + output}],
    }
    request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
        headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
        print("\nAI explanation:")
        print("".join(part.get("text", "") for part in data["content"]))
    except Exception as error:
        print(f"\nAI explanation failed: {error}")


def watch(stream):
    """Show output as it arrives and explain each known error once."""
    recent, seen = [], set()
    for line in stream:
        print(line, end="", flush=True)
        recent = (recent + [line])[-60:]
        found = explain(line)
        if found and found not in seen:
            seen.add(found)
            print(f"  >> Problem: {found[0]}\n  >> Hint:    {found[1]}", flush=True)
    return "".join(recent), bool(seen)


def main():
    command = sys.argv[1:]
    if command:
        program = shutil.which(command[0])
        if not program:
            sys.exit(f"Command not found: {command[0]}")
        process = subprocess.Popen(
            [program] + command[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace", env={**os.environ, "LC_ALL": "C"})
        output, matched = watch(process.stdout)
        code = process.wait()
        if code != 0 and not matched:
            ask_ai(output)
        sys.exit(code)
    if sys.stdin.isatty():
        sys.exit(__doc__)
    output, matched = watch(sys.stdin)
    if output and not matched:
        ask_ai(output)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
