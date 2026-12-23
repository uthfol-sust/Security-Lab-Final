"""Exercise 17 (optional): sed, paste and awk on sample copies of passwd/shadow."""
from common import *

with sandbox() as d:
    sh("printf 'root:x:0:0::/root:/bin/tcsh\\nann:x:1000:1000::/home/ann:/bin/bash\\n' > passwd; "
       "printf 'root:HASH1:1\\nann:HASH2:1\\n' > shadow", cwd=d, show=False)
    say("17-1")
    out = sh("sed 's|/bin/tcsh|/bin/sh|g' passwd > passwd.new; cat passwd.new", cwd=d)
    assert "tcsh" not in out
    say("\n17-2  (the course files are not available, so sample files are used)")
    out = sh("paste -d: passwd shadow | awk -F: '{printf \"%s %s\\n\", $1, $9}'", cwd=d)
    assert out.splitlines() == ["root HASH1", "ann HASH2"]
say("Verified.")
