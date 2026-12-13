#!/usr/bin/env python3
"""Dedicated Windows endpoint -> Station. Run one instance per signed-in user."""
import sys
sys.coinit_flags = 0  # WASAPI and pycaw must both use the MTA.
import json, logging, socket, threading, time
import comtypes
from pycaw.pycaw import AudioUtilities

STOP = threading.Event()
STATUS = {'audio': 'starting', 'control': 'starting'}
LOG = logging.getLogger('bridge')


class Remote:
    def __init__(self, host):
        self.host = host

    def request(self, command):
        with socket.create_connection((self.host, 4011), timeout=2) as sock:
            sock.settimeout(4)
            sock.sendall((json.dumps(command) + '\n').encode())
            with sock.makefile('rb') as f:
                reply = json.loads(f.readline(8192))
            if not reply.get('ok'):
                raise RuntimeError(reply.get('error', 'control failed'))
            return reply


def control(host, device):
    comtypes.CoInitializeEx(0)
    remote = Remote(host)
    previous = None
    last_remote = None
    settle_until = 0
    endpoint = None
    connected = False
    try:
        while not STOP.is_set():
            try:
                if endpoint is None:
                    dev = AudioUtilities.GetDeviceEnumerator().GetDevice(device)
                    endpoint = AudioUtilities.CreateDevice(dev).EndpointVolume
                current = (round(endpoint.GetMasterVolumeLevelScalar() * 100),
                           bool(endpoint.GetMute()))
                if not connected or current != previous:
                    target = 0 if current[1] else current[0]
                    state = remote.request({'op': 'set', 'volume': target})
                    LOG.info('Windows -> Station: %s%s', current[0], ' muted' if current[1] else '')
                    previous = current
                    # Luna quantizes volume in steps of five. Its acknowledged
                    # value must not be interpreted later as a physical button press.
                    last_remote = state['volume']
                    settle_until = time.monotonic() + 2
                else:
                    state = remote.request({'op': 'state'})
                    got = state['volume']
                    if time.monotonic() >= settle_until and got != last_remote:
                        if got == 0:
                            endpoint.SetMute(1, None)
                            previous = (current[0], True)
                        else:
                            endpoint.SetMasterVolumeLevelScalar(got / 100, None)
                            endpoint.SetMute(0, None)
                            previous = (got, False)
                        LOG.info('Station -> Windows: %s', got)
                        last_remote = got
                STATUS.update(control='connected', volume=state['volume'], station=state['audio'])
                connected = True
                STOP.wait(0.35)
            except Exception as exc:
                if connected or STATUS['control'] != str(exc):
                    LOG.warning('control: %s', exc)
                STATUS['control'] = str(exc)
                connected = False
                endpoint = None
                STOP.wait(1)
    finally:
        comtypes.CoUninitialize()
