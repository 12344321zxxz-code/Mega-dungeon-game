#!/bin/bash
# parse all scripts; prints only the first errors
"$(dirname "$0")/check_all_out.sh" | awk '!s[$0]++' | head -${LINES_:-8}
