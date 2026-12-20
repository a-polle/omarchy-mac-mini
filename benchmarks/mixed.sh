#!/bin/bash
set -eu
umask 077
for mode in baseline candidate candidate baseline baseline candidate;do
    odesk run -- python3 mixed.py "$mode" >>mixed.jsonl 2>>mixed.log
    sleep 15
done
