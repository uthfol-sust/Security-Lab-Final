"""Exercise 6-1: chmod in long (symbolic) format."""
from common import *

cases = [("a) user rw, group r, others r", "000", "u=rw,g=r,o=r", "644"),
         ("b) revoke group write only", "666", "g-w", "646"),
         ("c) add execute for user and group only", "644", "ug+x", "754")]
with sandbox() as d:
    for title, before, expr, after in cases:
        say(title)
        sh(f"touch f && chmod {before} f && chmod {expr} f && ls -l f", cwd=d)
        assert mode(f"{d}/f") == after
say("All verified.")
