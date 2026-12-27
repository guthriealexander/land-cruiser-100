PROJ="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -W)"
S="$PROJ/out/tmp"; T="$PROJ/src/tools"; mkdir -p "$S/af" "$S/pk" "$S/jt" "$S/v/st" "$S/bk"; cd "$PROJ/src"
for v in front rear side open openrear bay dash seats cargo under; do nice -n 15 /c/Tools/Blender/current/blender -b "$1" -P render.py -- "$S/v/st" $v > "$S/v/st_$v.log" 2>&1; done; echo DONE > "$S/v/st/done.txt"
