"""Exercise 7: numeric file modes."""
from common import *

def symbolic(m):
    return "".join(c if int(d) & b else "-" for d in m for c, b in zip("rwx", (4, 2, 1)))


say("7-1")
for m in ("666", "770", "640", "444"):
    say(f"  {m} = {symbolic(m)}  (user/group/others)")
say("7-2: -R (--recursive) changes a whole directory tree.")
say("7-3: x on a directory allows entering it (cd) and reaching the files inside it.")
say("\n7-4: trying each option on a test tree")
for expr in ("660", "770", "u+rw,g+rw,o-rwx"):
    with sandbox() as d:
        sh("umask 022; mkdir -p dir/sub && touch dir/sub/f", cwd=d, show=False)
        sh(f"chmod -R {expr} dir", cwd=d, show=False)
        try:
            say(f"  chmod -R {expr}: dir={mode(d + '/dir')} file={mode(d + '/dir/sub/f')}")
        except PermissionError:
            say(f"  chmod -R {expr}: dir={mode(d + '/dir')} (cannot even look inside)")
        sh("chmod -R u+rwx dir", cwd=d, show=False)
say("Answer: (c). 660 removes x from directories, so nobody can traverse them; 770 makes\n"
    "every file executable. (c) keeps x on directories and adds none to files. (It does not\n"
    "remove x bits files already have; 'chmod -R ug+rwX,o-rwx' is the usual idiom for dirs.)")
