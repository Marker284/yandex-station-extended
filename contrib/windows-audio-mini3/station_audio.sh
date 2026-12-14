#!/bin/sh
# Supervised station receiver. All deployed scripts must use LF line endings.
PID=/tmp/mini3_pc.pid
CHILD=/tmp/mini3_pc_child.pid
LOG=/tmp/mini3_pc.log
alive() { [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; }
case "$1" in
  run)
    trap '[ -f "$CHILD" ] && kill "$(cat "$CHILD")" 2>/dev/null; rm -f "$CHILD" "$PID"; exit 0' TERM INT
    while :; do
      /opt/bin/python3 -u /data/opt/mini3-pc/station_receiver_native.py &
      child_pid=$!
      echo "$child_pid" > "$CHILD"
      wait "$child_pid"
      sleep 2
    done
    ;;
  start)
    if alive; then echo 'station-audio already running'; exit 0; fi
    nohup /bin/sh /data/opt/mini3-pc/station_audio.sh run >>"$LOG" 2>&1 </dev/null &
    echo $! > "$PID"
    sleep 1
    alive
    ;;
  stop)
    [ -f "$PID" ] && kill "$(cat "$PID")" 2>/dev/null
    sleep 3
    rm -f "$CHILD" "$PID"
    ;;
  status)
    if alive; then echo 'station-audio running'; else echo 'station-audio stopped'; fi
    tail -5 "$LOG" 2>/dev/null
    ;;
  *) echo 'usage: station_audio.sh start|stop|status'; exit 1 ;;
esac
