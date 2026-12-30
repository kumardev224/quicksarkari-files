#!/bin/bash
# v.sh key a,b [a,b..]
cd /home/claude/pdf; k=$1; shift; for r in "$@"; do echo "--$k $r"; grep -v '^\s*$' $k.txt | sed 's/[ \t]\{3,\}/  /g' | sed -n "${r}p" | cut -c1-230; done
