#!/opt/bin/python3
"""Station audio service: one PCM sender, bounded buffers, JSON control."""
import json
import logging
import os
import select
import signal
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request


logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
LOG = logging.getLogger('station')
STOP = threading.Event()
STATS = {'connected': False, 'bytes': 0, 'sessions': 0, 'last_audio': 0, 'error': None}
ACTIVE_LOCK = threading.Lock()
VOLUME_LOCK = threading.Lock()



def luna(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request('http://127.0.0.1:8099' + path, data=data,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=1.5) as response:
        value = json.load(response)['percent']
    if not isinstance(value, (int, float)) or not 0 <= value <= 100:
        raise ValueError('invalid Luna volume')
    return round(value)


def volume(value=None):
    with VOLUME_LOCK:
        try:
            if value is not None:
                luna('/api/volume/set', {'percent': max(0, min(100, int(value)))})
            return luna('/api/volume')
        except Exception as exc:
            LOG.warning('Luna fallback: %s', exc)
            if value is not None:
                subprocess.run(['amixer', '-c', '0', 'sset', 'Master',
                                str(round(max(0, min(100, int(value))) * 255 / 100))],
                               capture_output=True, timeout=2, check=True)
            result = subprocess.run(['amixer', '-c', '0', 'sget', 'Master'],
                                    capture_output=True, text=True, timeout=2, check=True)
            import re
            return int(re.search(r'\[(\d+)%\]', result.stdout)[1])


class Control(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            self.exchange()
        except OSError:
            pass  # A client can disappear during sleep, reconnect or shutdown.

    def exchange(self):
        self.request.settimeout(4)
        while not STOP.is_set():
            line = self.rfile.readline(4097)
            if not line or len(line) > 4096:
                return
            try:
                cmd = json.loads(line)
                if cmd.get('op') == 'set':
                    volume(cmd['volume'])
                elif cmd.get('op') != 'state':
                    raise ValueError('unknown operation')
                audio = dict(STATS)
                result = {'ok': True, 'volume': volume(), 'audio': audio,
                          'service': 'station-audio-v3'}
            except Exception as exc:
                result = {'ok': False, 'error': str(exc)}
            self.wfile.write((json.dumps(result) + '\n').encode())
            self.wfile.flush()


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
