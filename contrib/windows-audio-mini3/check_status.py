"""Read-only health check; exit 0 only when both sides are actively working."""
import json
import pathlib
import socket
import time

root = pathlib.Path(__file__).resolve().parent
try:
    config = json.loads((root / 'config.json').read_text(encoding='utf-8'))
    local = json.loads((root / 'bridge_status.json').read_text(encoding='utf-8'))
    with socket.create_connection((config['host'], 4011), timeout=3) as sock:
        sock.settimeout(4)
        sock.sendall(b'{"op":"state"}\n')
        remote = json.loads(sock.makefile('rb').readline(8192))
    assert time.time() - local['updated'] < 4, 'Windows bridge status is stale'
    assert local['audio'] == 'connected', local['audio']
    if local.get('transport') == 'opus-rtp':
        assert local.get('encoder_pid'), 'FFmpeg encoder not running'
    assert local['control'] == 'connected', local['control']
    assert remote['ok'], remote
    assert remote['audio']['connected'], 'Station has no audio connection'
    assert time.time() - remote['audio']['last_audio'] < 4, 'No recent decoded audio'
    assert time.time() - remote['audio']['last_playback'] < 4, 'Playback is stalled'
    first_bytes = remote['audio']['bytes']
    first_underruns = remote['audio'].get('alsa_underruns', 0)
    time.sleep(2.2)
    with socket.create_connection((config['host'], 4011), timeout=3) as sock:
        sock.settimeout(4)
        sock.sendall(b'{"op":"state"}\n')
        later = json.loads(sock.makefile('rb').readline(8192))
    assert later['ok'], later
    assert later['audio']['bytes'] > first_bytes, 'Decoded audio stopped advancing'
    assert later['audio'].get('alsa_underruns', 0) == first_underruns, 'New ALSA underrun occurred'
    remote = later
    assert remote['audio']['error'] is None, remote['audio']['error']
    print(json.dumps({'health': 'OK', 'windows': local, 'station': remote}, ensure_ascii=False, indent=2))
except Exception as exc:
    print('FAIL:', exc)
    raise SystemExit(1)
