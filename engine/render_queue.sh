#!/bin/bash
cd "$(dirname "$0")"
for v in "$@"; do
  s=$(date +%s); python3 videos.py $v > out/log_$v.txt 2>&1; echo "$v exit=$? $(( $(date +%s)-s ))s" >> out/queue.log
done
