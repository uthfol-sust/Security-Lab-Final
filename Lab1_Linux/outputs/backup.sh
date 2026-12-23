#!/bin/bash
input=${1:-$HOME}
output=/tmp/$(whoami)_home_$(date +%Y-%m-%d_%H%M%S).tar.gz
tar -czf "$output" "$input" 2>/dev/null
echo "Files included: $(find "$input" -type f | wc -l)"
echo "Directories included: $(find "$input" -type d | wc -l)"
ls -l "$output"
