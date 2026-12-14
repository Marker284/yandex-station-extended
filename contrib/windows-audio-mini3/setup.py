"""Install the Mini 3 receiver over SSH and launch the Windows sender."""
import argparse
import io
import ipaddress
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parent
REMOTE = '/data/opt/mini3-pc'
FILES = ('station_audio.sh', 'station_audio.sdp', 'station_receiver.py', 'station_receiver_native.py')
CONFIG = ROOT / 'config.json'


def endpoints():
    from pycaw.pycaw import AudioUtilities
    devices = [d for d in AudioUtilities.GetAllDevices()
               if d.state.value == 1 and 'VB-Audio Virtual Cable' in (d.FriendlyName or '')
               and '16ch' not in d.FriendlyName.lower()]
    result = {}
    for flow, key in enumerate(('playback_device', 'capture_device')):
        matches = [d for d in devices if d.id.startswith('{0.0.%d.' % flow)]
        if len(matches) != 1:
            sys.exit('Check VB-CABLE playback and recording devices: ' + key)
        print(key, matches[0].FriendlyName)
        result[key] = matches[0].id
    return result


def ssh(host, port, command, data=None):
    subprocess.run(['ssh', '-T', '-o', 'ConnectTimeout=8', '-p', str(port),
                    'root@' + str(ipaddress.IPv4Address(host)), command],
                   input=data, check=True)


def package():
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        for name in FILES:
            data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
            item = tarfile.TarInfo(name)
            item.size = len(data)
            tar.addfile(item, io.BytesIO(data))
    return buf.getvalue()


def start():
    (ROOT / 'bridge.stop').unlink(missing_ok=True)
    subprocess.Popen([str(Path(sys.executable).with_name('pythonw.exe')),
                      str(ROOT / 'bridge_supervisor.py')], cwd=ROOT,
                     creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['probe', 'install', 'start', 'stop', 'remove', 'status'])
    parser.add_argument('host', nargs='?', type=ipaddress.IPv4Address)
    parser.add_argument('--port', type=int, default=2222)
    args = parser.parse_args()
    if args.action in ('probe', 'install'):
        if not args.host or not args.host.is_private or args.host.is_loopback:
            parser.error('Specify the Station LAN IPv4 address')
        host = str(args.host)
        config = dict(host=host, port=args.port, **endpoints())
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        for option, name in [('-devices', b'dshow'), ('-encoders', b'libopus')]:
            if name not in subprocess.check_output([ff, '-hide_banner', option], stderr=subprocess.STDOUT):
                sys.exit('Missing FFmpeg component: ' + name.decode())
        ssh(host, args.port, """set -e
grep -qi bergamot /proc/device-tree/model
test -x /opt/bin/ffmpeg
command -v aplay
command -v amixer
command -v tar
grep speakers /etc/asound.conf
/opt/bin/python3 -c 'import array,fcntl,logging,select,socketserver,urllib.request; print(fcntl.F_SETPIPE_SZ)'
/opt/bin/ffmpeg -hide_banner -decoders 2>&1 | grep opus
echo 'Station probe OK'""")
        if args.action == 'probe':
            return
        if CONFIG.exists():
            sys.exit('Already configured. Use start or remove first.')
        ssh(host, args.port, """set -e
cd /data/opt
test ! -e mini3-pc
/opt/bin/python3 -c 'import socket; pairs=[(socket.socket(socket.AF_INET,t),p) for t,p in [(1,4011),(2,4020),(2,4021)]]; [s.bind(("",p)) for s,p in pairs]'
mkdir mini3-pc
trap 'mv /data/opt/mini3-pc /data/opt/mini3-pc.failed-$(date +%s)' EXIT
cd mini3-pc
tar -xf -
/opt/bin/python3 -c 'import station_receiver_native'
touch .installed
sh station_audio.sh start
trap - EXIT""", package())
        CONFIG.write_text(json.dumps(config, indent=2), encoding='utf8')
        start()
        time.sleep(6)
    else:
        config = json.loads(CONFIG.read_text(encoding='utf8'))
        if args.action in ('stop', 'remove'):
            (ROOT / 'bridge.stop').touch()
            time.sleep(2)
            command = 'cd ' + REMOTE + ' && test -f .installed && sh station_audio.sh stop'
            if args.action == 'remove':
                command += ' && cd .. && mv mini3-pc mini3-pc.disabled-$(date +%s)'
            ssh(config['host'], config['port'], command)
            if args.action == 'remove':
                CONFIG.unlink()
            return
        if args.action == 'start':
            ssh(config['host'], config['port'], 'cd ' + REMOTE + ' && sh station_audio.sh start')
            start()
            time.sleep(6)
    subprocess.run([sys.executable, str(ROOT / 'check_status.py')], check=True)


if __name__ == '__main__':
    os.chdir(ROOT)
    main()
