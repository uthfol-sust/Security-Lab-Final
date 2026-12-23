"""Exercise 12-1: order of redirections. stdio is simulated (O=stdout, E=stderr)."""
from common import *

STDIO = "stdio(){ echo OOO; echo EEE >&2; }; "
for label, cmd in [("a", "stdio >file1"), ("b", "stdio 2>&1 >file1"), ("c", "stdio >file1 2>&1")]:
    with sandbox() as d:
        # the outer { } 2>errlog stands in for the terminal's stderr
        screen = sh(STDIO + "{ " + cmd + "; } 2>errlog", cwd=d, show=False)
        err = sh("cat errlog", cwd=d, show=False)
        file1 = sh("cat file1", cwd=d, show=False).split()
        say(f"({label}) {cmd}\n    file1={file1} original stdout={screen.split()} original stderr={err.split()}")
say("\na) stdout -> file1, stderr -> terminal\n"
    "b) stderr -> where stdout pointed before (terminal), stdout -> file1\n"
    "c) both -> file1")
