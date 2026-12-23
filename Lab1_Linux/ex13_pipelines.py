"""Exercise 13: pipelines."""
from common import *

STDIO = "stdio(){ echo 'out fail'; echo 'err FAIL' >&2; }; "
say("13-1 a) lists directory entries whose names contain 'doc', ignoring case")
with sandbox() as d:
    sh("touch Doc1 mydocs notes && ls | grep -i doc", cwd=d)
say("\nb) searches both stdout and stderr for 'fail'")
sh(STDIO + "stdio 2>&1 | grep -i fail")
say("\nc) searches only stderr; stdout is discarded")
assert sh(STDIO + "stdio 2>&1 >/dev/null | grep -i fail") == "err FAIL"
say("\n13-2 a)")
sh("ls -laR ~ > /tmp/HOMEFILES 2>/dev/null; wc -l /tmp/HOMEFILES", timeout=600)
say("\nb) world-writable files, errors discarded (symlinks excluded by -type f)")
sh("find / -path /proc -prune -o -type f -perm -o=w -print 2>/dev/null | head -20", timeout=600)
