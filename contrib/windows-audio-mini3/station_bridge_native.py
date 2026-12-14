"""FFmpeg DirectShow -> Opus/RTP; no Python audio capture/network scheduling."""
import ctypes
from ctypes import wintypes
import json
import logging
from logging.handlers import RotatingFileHandler
import pathlib
import subprocess
import threading
import time
import imageio_ffmpeg
from native_job import NativeJob
from station_bridge import control, STATUS, STOP

ROOT = pathlib.Path(__file__).resolve().parent
LOG = logging.getLogger('bridge')


def native_audio(config):
    job = NativeJob()
    try:
        while not STOP.is_set():
            source = config['capture_device'].split('.')[-1].strip('{}').upper()
            source = r'audio=@device_cm_{33D9A762-90C8-11D0-BD43-00A0C911CE86}\wave_{' + source + '}'
            args = [imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin', '-hide_banner', '-loglevel', 'warning',
                    '-f', 'dshow', '-audio_buffer_size', '40', '-sample_rate', '48000',
                    '-channels', '2', '-rtbufsize', '2M', '-i', source,
                    '-af', 'asetpts=N/SR/TB', '-ac', '2', '-ar', '48000',
                    '-c:a', 'libopus', '-b:a', '192k', '-application', 'lowdelay',
                    '-frame_duration', '10',
                    '-payload_type', '96', '-flush_packets', '1', '-f', 'rtp',
                    'rtp://%s:4020?pkt_size=1200' % config['host']]
            process = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                       creationflags=subprocess.CREATE_NO_WINDOW)
            job.add(process)
            STATUS.update(audio='connected', transport='opus-rtp', encoder_pid=process.pid,
                          bitrate=192000, native_warnings=0)
            LOG.info('native FFmpeg encoder started, Opus 192k stereo -> UDP 4020')
            for raw in iter(process.stderr.readline, b''):
                text = raw.decode(errors='replace').strip()
                if 'Guessed Channel Layout' in text:
                    continue
                STATUS['native_warnings'] += 1
                LOG.warning('ffmpeg: %s', text)
            process.wait()
            STATUS['audio'] = 'encoder exited: %s' % process.returncode
            LOG.warning(STATUS['audio'])
            STOP.wait(2)
    finally:
        job.close()


def main():
    config = json.loads((ROOT / 'config.json').read_text(encoding='utf-8'))
    ctypes.windll.kernel32.CreateMutexW.restype = wintypes.HANDLE
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, 'Local\\StationMini3AudioBridge')
    if ctypes.windll.kernel32.GetLastError() == 183:
        return
    handler = RotatingFileHandler(ROOT / 'bridge.log', maxBytes=1_000_000, backupCount=2, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    for fn, args in [(control, (config['host'], config['playback_device'])),
                     (native_audio, (config,))]:
        threading.Thread(target=fn, args=args, daemon=True).start()
    try:
        while not STOP.wait(1):
            temporary = ROOT / 'bridge_status.tmp'
            temporary.write_text(json.dumps({**STATUS, 'updated': time.time()}, ensure_ascii=False), encoding='utf-8')
            try:
                temporary.replace(ROOT / 'bridge_status.json')
            except OSError:
                pass
    except KeyboardInterrupt:
        STOP.set()
    finally:
        ctypes.windll.kernel32.CloseHandle(mutex)


if __name__ == '__main__':
    main()
