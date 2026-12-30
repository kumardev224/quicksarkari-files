#!/bin/bash
# dig.sh key url [extra-regex] : download + extract + print relevant lines
cd /home/claude/pdf; k=$1; u=$2; x=${3:-zzzz}
[ -s $k.txt ] || { curl -sSL -m 90 -o $k.pdf "$u"; file $k.pdf | grep -q PDF || { echo "$k NOT PDF: $(file $k.pdf|cut -c1-80)"; exit; }; pdftotext -layout $k.pdf $k.txt; }
echo "=== $k pages $(pdfinfo $k.pdf 2>/dev/null|awk '/Pages/{print $2}') words $(wc -w <$k.txt)"
grep -v '^\s*$' $k.txt | sed 's/[ \t]\{3,\}/  /g' | grep -niE "negative marking|marks? (will|shall) be|duration|no\.? of questions|total marks|written (test|exam)|computer based|CBT|skill test|typing|age (limit|relax)|relaxation|upper age|probation|stipend|bond|exam(ination)? cent|hard ?copy|(^|\W)UR(\W|$).*(SC|OBC)|helpdesk|help ?line|e-?mail|place of posting|qualifying marks|minimum qualifying|$x" | cut -c1-260 | awk '!s[$0]++' | head -${N:-45}
