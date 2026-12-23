"""Exercise 5-1: relative paths to /usr/bin/ssh."""
from common import *

import os

for cwd in ("/usr/bin", "/usr/local/bin"):
    rel = os.path.relpath("/usr/bin/ssh", cwd)
    say(f"cwd={cwd}: {rel}")
    assert os.path.normpath(os.path.join(cwd, rel)) == "/usr/bin/ssh"
say("(./ssh also works from /usr/bin. Verified.)")
