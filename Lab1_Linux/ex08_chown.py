"""Exercise 8-1: change owner and group of a whole tree."""
from common import *

say("Command: chown -R user:group directory   (changing the owner needs sudo)")
with sandbox() as d:
    sh('mkdir -p dir/sub && touch dir/sub/f && chown -R "$(id -un):$(id -gn)" dir && ls -lR dir', cwd=d)
