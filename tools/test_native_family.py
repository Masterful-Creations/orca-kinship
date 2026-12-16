"""Exercise the native Family View against four loopback-only printer/camera fixtures."""
from __future__ import annotations

import argparse
import base64
from datetime import datetime
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import struct
import subprocess
import threading
import time
import zlib

from orca_build_paths import NATIVE_APP
from test_native_plates import ROOT, write_config


def png(frame: int, index: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data))
    color = bytes(((30 + index * 50 + frame * 7) % 256, (100 + index * 20) % 256, 170))
    rows = (b'\0' + color * 320) * 180
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!IIBBBBB', 320, 180, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b'')


JPEG_FRAMES = [base64.b64decode(value) for value in ['/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAC0AUADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwCjRRRX0h8aFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQB//9k=', '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAC0AUADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDHooor5o+qCiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooA//9k=']]


class FamilyMock:
    def __init__(self):
        owner = self
        self.stop = threading.Event()
        self.events: list[dict] = []
        self.frames = [0] * 4
        self.video_frames = [0] * 4
        self.states = ['printing', 'standby', 'paused', 'error']

        class Handler(BaseHTTPRequestHandler):
            def handle(self):
                try:
                    super().handle()
                except ConnectionResetError:
                    pass  # The native adapter closes persistent connections at shutdown.
            protocol_version = 'HTTP/1.1'

            def log_message(self, *_):
                pass

            def status(self, index):
                return {'print_stats': {'state': owner.states[index], 'filename': f'family-{index}.gcode',
                                        'print_duration': 600, 'total_duration': 660},
                        'display_status': {'progress': .25}, 'virtual_sdcard': {'progress': .5}, 'webhooks': {'state': 'ready'},
                        'extruder': {'temperature': 210, 'target': 210},
                        'heater_bed': {'temperature': 60, 'target': 60}, 'fan': {'speed': .5}}

            def reply(self, value):
                body = json.dumps(value).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                parts = self.path.split('/')
                index = self.server.family_index
                owner.events.append({'method': 'GET', 'path': self.path, 'at': time.time()})
                if '/websocket' in self.path:
                    key = self.headers['Sec-WebSocket-Key']
                    accept = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
                    self.send_response(101)
                    self.send_header('Upgrade', 'websocket')
                    self.send_header('Connection', 'Upgrade')
                    self.send_header('Sec-WebSocket-Accept', accept)
                    self.end_headers()
                    try:
                        while not owner.stop.is_set():
                            body = json.dumps({'jsonrpc': '2.0', 'method': 'notify_status_update', 'params': [self.status(index), time.monotonic()]}).encode()
                            header = bytes([0x81, len(body)]) if len(body) < 126 else b'\x81\x7e' + struct.pack('!H', len(body))
                            self.wfile.write(header + body)
                            self.wfile.flush()
                            owner.stop.wait(.5)
                    except (ConnectionError, OSError):
                        pass
                elif '/stream.mjpg' in self.path:
                    self.send_response(200)
                    self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
                    self.end_headers()
                    try:
                        while not owner.stop.is_set():
                            body = JPEG_FRAMES[owner.video_frames[index] % 2]
                            self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: ' + str(len(body)).encode() + b'\r\n\r\n' + body + b'\r\n')
                            self.wfile.flush()
                            owner.video_frames[index] += 1
                            owner.events.append({'method': 'FRAME', 'path': self.path, 'at': time.time(), 'printer': index})
                            owner.stop.wait(.1)
                    except (ConnectionError, OSError):
                        pass
                elif '/camera.png' in self.path:
                    owner.frames[index] += 1
                    body = png(owner.frames[index], index)
                    self.send_response(200)
                    self.send_header('Content-Type', 'image/png')
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif '/server/info' in self.path:
                    self.reply({'result': {'hostname': f'family-{index}', 'moonraker_version': 'mock', 'klippy_state': 'ready'}})
                elif '/server/webcams/list' in self.path:
                    camera = {'name': 'Family camera', 'enabled': True, 'snapshot_url': f'http://127.0.0.1:{self.server.server_port}/camera.png'}
                    if index < 3:
                        camera.update(service='mjpegstreamer', stream_url=f'http://127.0.0.1:{self.server.server_port}/stream.mjpg')
                    self.reply({'result': {'webcams': [camera]}})
                elif '/server/files/metadata?' in self.path:
                    self.reply({'result': {'estimated_time': 3600}})
                elif '/printer/objects/list' in self.path:
                    self.reply({'result': {'objects': list(self.status(index))}})
                elif '/printer/objects/query' in self.path:
                    self.reply({'result': {'status': self.status(index)}})
                elif '/server/files/directory' in self.path:
                    self.reply({'result': {'disk_usage': {'free': 1000000000}}})
                else:
                    self.reply({'result': {}})

            def do_POST(self):
                owner.events.append({'method': 'POST', 'path': self.path, 'at': time.time()})
                self.reply({'error': 'Mutations are not allowed in the Family View fixture'})

        self.servers = []
        for index in range(4):
            server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
            server.family_index = index
            server.daemon_threads = True
            self.servers.append(server)
            threading.Thread(target=server.serve_forever, daemon=True).start()

    def connections(self):
        return [{'device_id': f'family-{i}', 'name': f'Family {name}', 'host': f'http://127.0.0.1:{self.servers[i].server_port}'}
                for i, name in enumerate(['printing', 'idle', 'paused', 'error'])]

    def close(self):
        self.stop.set()
        for server in self.servers:
            server.shutdown()
            server.server_close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, default=NATIVE_APP / 'src/Release/orca-pod-integration.exe')
    args = parser.parse_args()
    output = ROOT / 'native/integration-runs' / datetime.now().strftime('%Y%m%d-%H%M%S-family')
    output.mkdir(parents=True)
    write_config(output / 'data/OrcaSlicer.conf', fleet=True)
    mock = FamilyMock()
    summary = {'status': 'running', 'directory': str(output)}
    (output / 'connections.json').write_text(json.dumps(mock.connections()), encoding='utf-8')
    print('Family View test artifacts: ' + str(output), flush=True)
    try:
        env = dict(os.environ, ORCA_POD_TEST_DIR=str(output), ORCA_POD_TEST_MODE='family')
        startup = None
        if os.name == 'nt':
            # The agent's shell is hidden. This visual test needs a visible app,
            # rather than inheriting the shell's SW_HIDE startup flag.
            startup = subprocess.STARTUPINFO()
            startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup.wShowWindow = 1  # SW_SHOWNORMAL
        with (output / 'process.log').open('wb') as log:
            subprocess.run([str(args.exe), '--datadir', str(output / 'data')], env=env, startupinfo=startup,
                           stdout=log, stderr=subprocess.STDOUT, timeout=150, check=True)
        report = json.loads((output / 'family-report.json').read_text(encoding='utf-8'))
        assert report['status'] == 'passed', report.get('error')
        assert all(count >= 2 for count in mock.frames), mock.frames
        assert all(count >= 10 for count in mock.video_frames[:3]), mock.video_frames
        assert mock.video_frames[3] == 0
        assert not any(event['method'] == 'POST' for event in mock.events), 'Monitoring issued a mutation'
        hidden = (output / 'family-hidden').stat().st_mtime
        visible = (output / 'family-visible').stat().st_mtime
        assert visible - hidden >= 6
        assert not any((event['method'] == 'FRAME' or '/camera.png' in event['path']) and hidden + 3 < event['at'] < visible for event in mock.events), 'Hidden Family View kept requesting camera frames'
        snapshots = (output / 'family-snapshots-mode').stat().st_mtime
        live = (output / 'family-live-mode').stat().st_mtime
        assert not any(event['method'] == 'FRAME' and snapshots + 3 < event['at'] < live for event in mock.events), 'Snapshots mode kept a video stream running'
        metadata = [event for event in mock.events if '/server/files/metadata?' in event['path']]
        assert len(metadata) == 4, 'Job metadata must be cached, rather than requested every status update'
        summary.update(status='passed', native_checks=len(report['checks']), decoded_live_streams=3, snapshot_only_cameras=1, video_frames=mock.video_frames, metadata_requests=len(metadata),
                       camera_requests=mock.frames, hidden_previews_stopped=True, print_mutations=0)
    except Exception as error:
        summary.update(status='failed', error=str(error))
    finally:
        mock.close()
        (output / 'mock-events.json').write_text(json.dumps(mock.events, indent=2), encoding='utf-8')
        (output / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
