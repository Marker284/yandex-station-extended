#!/opt/bin/python3
"""Native FFmpeg RTP/Opus -> ALSA; Python handles control and supervision only."""
import os
import fcntl
import select
from array import array
import signal
import subprocess
import threading
import time
from station_receiver import STOP, STATS, LOG, Server, Control

STATS.update(transport='opus-rtp', bitrate=192000, decoder_restarts=0,
             rtp_errors=0, alsa_underruns=0)


def progress(fd):
    with os.fdopen(fd) as lines:
        for line in lines:
            key, _, value = line.strip().partition('=')
            if key == 'total_size' and value.isdigit():
                STATS['bytes'] = int(value)
            elif key == 'out_time_us' and value.lstrip('-').isdigit():
                STATS['decoded_seconds'] = int(value) / 1e6


def errors(stream, kind):
    for raw in iter(stream.readline, b''):
        text = raw.decode(errors='replace').strip()
        lower = text.lower()
        if 'underrun' in lower:
            STATS['alsa_underruns'] += 1
        elif any(x in lower for x in ('missed', 'max delay', 'corrupt', 'error')):
            STATS['rtp_errors'] += 1
        LOG.warning('%s: %s', kind, text)


def terminate(process):
    if process and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def shorten(pcm, remove):
    """Crossfade 2 ms of stereo across a frame-aligned skip."""
    samples = array('h', pcm[:384])
    following = array('h', pcm[remove:remove + 384])
    for i, sample in enumerate(samples):
        weight = i // 2
        samples[i] = (sample * (95 - weight) + following[i] * weight) // 95
    pcm[:remove + 384] = samples.tobytes()


def relay(decoder, player):
    # Read independently of ALSA. One writable pipe page holds one 20 ms period.
    source, sink = decoder.stdout.fileno(), player.stdin.fileno()
    fcntl.fcntl(sink, fcntl.F_SETPIPE_SZ, 4096)
    os.set_blocking(sink, False)
    pcm = bytearray()
    last_output = time.monotonic()
    high_since = None
    STATS.update(queue_ms=0, trimmed_ms=0, connected=False, bytes=0)
    while not STOP.is_set():
        reads, writes, _ = select.select([source], [sink] if len(pcm) >= 3840 else [], [], 0.25)
        now = time.monotonic()
        if reads:
            data = os.read(source, 32768)
            if not data:
                raise RuntimeError('decoder output closed')
            pcm.extend(data)
            STATS['last_audio'] = time.time()
        if len(pcm) > 192 * 120:
            skip = (len(pcm) // 192 - 50) * 192
            shorten(pcm, skip)
            STATS['trimmed_ms'] += skip // 192
        if writes:
            # Only correct persistent backlog. Allow ordinary Wi-Fi bursts to drain.
            if len(pcm) < 192 * 55:
                high_since = None
            elif high_since is None:
                high_since = now
            elif now - high_since >= 0.5:
                shorten(pcm, 192 * 5)
                STATS['trimmed_ms'] += 5
                high_since = now
            count = os.write(sink, pcm[:3840])
            del pcm[:count]
            last_output = now
            STATS.update(last_playback=time.time(), connected=True, error=None)
        STATS['queue_ms'] = len(pcm) // 192
        if now - last_output > 4:
            STATS['connected'] = False
        if now - last_output > 12 or player.poll() is not None:
            raise RuntimeError('playback stopped advancing')


def playback():
    while not STOP.is_set():
        decoder = player = None
        read_fd, write_fd = os.pipe()
        try:
            args = ['/opt/bin/ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'warning',
                    '-protocol_whitelist', 'file,udp,rtp', '-max_delay', '100000',
                    '-i', '/data/opt/mini3-pc/station_audio.sdp', '-map', '0:a:0',
                    '-af', 'aresample=48000:async=1000:min_hard_comp=0.1:first_pts=0',
                    '-ac', '2', '-ar', '48000', '-f', 's16le',
                    '-stats_period', '1', '-progress', 'pipe:%s' % write_fd, 'pipe:1']
            decoder = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       pass_fds=(write_fd,), bufsize=0)
            # Keep decoded PCM queued between FFmpeg and ALSA under about 43 ms.
            try:
                fcntl.fcntl(decoder.stdout.fileno(), fcntl.F_SETPIPE_SZ, 8192)
            except OSError as exc:
                LOG.warning('Could not limit PCM pipe: %s', exc)
            os.close(write_fd)
            write_fd = None
            threading.Thread(target=progress, args=(read_fd,), daemon=True).start()
            read_fd = None
            player = subprocess.Popen(['aplay', '-D', 'speakers', '-f', 'S16_LE', '-c', '2',
                                       '-r', '48000', '-t', 'raw', '-q', '-B', '100000',
                                       '-F', '20000'], stdin=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
            STATS.update(player_pid=player.pid, decoder_pid=decoder.pid, connected=False)
            STATS['sessions'] += 1
            threading.Thread(target=errors, args=(decoder.stderr, 'ffmpeg'), daemon=True).start()
            threading.Thread(target=errors, args=(player.stderr, 'aplay'), daemon=True).start()
            LOG.info('native Opus receiver ready on UDP 4020')
            relay(decoder, player)
        except Exception as exc:
            STATS['error'] = str(exc)
            STATS['decoder_restarts'] += 1
            LOG.warning('native playback: %s', exc)
        finally:
            terminate(decoder)
            terminate(player)
            for fd in (read_fd, write_fd):
                if fd is not None:
                    os.close(fd)
        STOP.wait(1)


def main():
    signal.signal(signal.SIGTERM, lambda *_: STOP.set())
    signal.signal(signal.SIGINT, lambda *_: STOP.set())
    control = Server(('0.0.0.0', 4011), Control)
    threading.Thread(target=control.serve_forever, daemon=True).start()
    worker = threading.Thread(target=playback)
    worker.start()
    STOP.wait()
    control.shutdown()
    worker.join(timeout=8)


if __name__ == '__main__':
    main()
