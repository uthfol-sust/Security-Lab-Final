"""Exercise 16: the pager less."""
from common import *

say("16-1  g   (or <) : beginning of file\n16-2  G   (or >) : end of file\n"
    "16-3  /option then Enter\n16-4  n   (N goes backwards)\n"
    "16-5  a) ForwardX11 defaults to 'no'\n"
    "      b) the server needs the xauth package installed")
say("\nCheck on this machine:")
sh("zcat /usr/share/doc/openssh-client/README.Debian.gz 2>/dev/null | grep -i -B2 -A3 -E 'forwardx11|xauth' "
   "|| echo 'README.Debian.gz not found (install openssh-client)'")
