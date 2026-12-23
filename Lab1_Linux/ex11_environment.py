"""Exercise 11: environment variables."""
from common import *

say("11-1  PATH is the list of directories the shell searches for commands.")
sh("env | grep '^PATH='")
say("\n11-2  HOME normally holds the current user's home directory.")
sh("echo $HOME")
say("\n11-3")
out = sh('export PATH="/data/kurs/adit/bin:/data/kurs/TDDI09/bin:$PATH"; echo $PATH')
assert out.startswith("/data/kurs/adit/bin:/data/kurs/TDDI09/bin:")
say("Verified.")
