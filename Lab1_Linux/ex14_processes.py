"""Exercise 14: processes and jobs (signals sent the same way the keys/commands do)."""
from common import *

import shutil
import signal
import subprocess
import time

CMD = ["ping", "127.0.0.1"] if shutil.which("ping") else ["sleep", "600"]


def start():
    p = subprocess.Popen(CMD, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    return p


def state(pid):
    return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0]


say("14-1  Ctrl+Z = SIGTSTP (suspend), fg = SIGCONT, Ctrl+C = SIGINT")
p = start()
p.send_signal(signal.SIGSTOP)  # SIGSTOP works even without a controlling terminal
time.sleep(0.3)
say(f"after suspend: state {state(p.pid)} (T = stopped)")
assert state(p.pid) == "T"
p.send_signal(signal.SIGCONT)
time.sleep(0.3)
say(f"after resume: state {state(p.pid)}")
p.send_signal(signal.SIGINT)
p.wait(timeout=5)
say("terminated")

say("\n14-2  ping 127.0.0.1 >/dev/null &   then   ps aux | grep ping   then   kill PID")
p = start()
sh(f"ps -p {p.pid} -o pid,stat,cmd")
sh(f"kill {p.pid}")
p.wait(timeout=5)

say("\n14-3  kill -9 pid sends SIGKILL, which cannot be caught or ignored.\n"
    "kill -9 -1 sends SIGKILL to EVERY process you may signal (as root: nearly the whole\n"
    "system). This script deliberately does not run it.")

say("\n14-4  pkill ping  (here limited to this script's children, so nothing else dies)")
p = start()
if shutil.which("pkill"):
    sh(f"pkill -P $PPID -x {CMD[0]}")
else:
    p.terminate()
p.wait(timeout=5)
say("terminated. Verified.")
