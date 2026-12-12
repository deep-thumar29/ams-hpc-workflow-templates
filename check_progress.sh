#!/bin/bash
# Show the current loading of every GCMC job listed in joblist.txt.
# Reads the last "Inserted: N" line that AMS writes to NAME.results/ams.log.
#
#   bash check_progress.sh                # molecules inserted so far
#   PRELOADED=2 bash check_progress.sh    # add molecules present at the start
PRELOADED=${PRELOADED:-0}
while read -r name; do
  [ -z "$name" ] && continue
  log="${name}.results/ams.log"
  if [ -f "$log" ]; then
    ins=$(grep -o "Inserted: *[0-9]*" "$log" | tail -1 | awk '{print $NF}')
    steps=$(grep -c "Inserted:" "$log")
    echo "$name  steps=$steps  inserted=${ins:-0}  n=$(( ${ins:-0} + PRELOADED ))"
  else
    echo "$name  not started"
  fi
done < joblist.txt
