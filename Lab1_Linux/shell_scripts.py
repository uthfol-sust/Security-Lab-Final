"""Shell scripting examples from the manual: written to outputs/ and executed."""
from common import *

SCRIPTS = {
    "hello.sh": 'echo "Hello World"',
    "welcome.sh": '''greeting="Welcome"
user=$(whoami)
day=$(date +%A)
echo "$greeting back $user! Today is $day."
echo "Your Bash shell version is: $BASH_VERSION. Enjoy!"''',
    "backup.sh": '''input=${1:-$HOME}
output=/tmp/$(whoami)_home_$(date +%Y-%m-%d_%H%M%S).tar.gz
tar -czf "$output" "$input" 2>/dev/null
echo "Files included: $(find "$input" -type f | wc -l)"
echo "Directories included: $(find "$input" -type d | wc -l)"
ls -l "$output"''',
    "compare.sh": '''[ "UNIX" = "GNU" ]; echo "strings equal? exit status $?"
[ 100 -eq 100 ]; echo "numbers equal? exit status $?"''',
    "ifelse.sh": '''num_a=400; num_b=200
if [ $num_a -lt $num_b ]; then echo "$num_a is less than $num_b!"
else echo "$num_a is greater than $num_b!"; fi''',
}
for name, body in SCRIPTS.items():
    path = OUT / name
    path.write_text("#!/bin/bash\n" + body + "\n")
    path.chmod(0o755)
    if name == "backup.sh":  # demo on the outputs folder, not your whole home
        sh(f"bash '{path}' '{OUT}'")
    else:
        sh(f"bash '{path}'")
