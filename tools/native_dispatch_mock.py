"""Loopback-only Moonraker test server; records uploads and start requests."""
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import time
from threading import Thread


class DispatchMock:
    def __init__(self):
        owner = self
        self.events = []
        self.u1_queries = 0
        self.slow_release = None

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def reply(self, value):
                body = json.dumps(value).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                owner.events.append(dict(method='GET', path=self.path))
                if '/printer/objects/query' in self.path:
                    if '/invalid-status/' in self.path:
                        self.reply({'result': 'unexpected printer reply'})
                        return
                    if 'print_task_config' in self.path:
                        colors = ['FF0000FF', '00FF00FF', '0000FFFF', 'FFFFFFFF']
                        if '/changed/' in self.path:
                            colors[1] = 'FFFF00FF'
                        self.reply({'result': {'status': {'print_task_config': {
                            'filament_exist': [True] * 4, 'filament_type': ['PLA'] * 4,
                            'filament_vendor': ['Generic'] * 4, 'filament_color_rgba': colors,
                            'auto_replenish_filament': True, 'replenish_ignore_color': False,
                            'filament_entangle_detect': True, 'filament_entangle_sen': 'medium',
                            'end_led_turn_off': False, 'end_unload_filament': [False, True, False, True]},
                            'configfile': {'settings': {
                                'filament_feed left': {'filament_ch_1': 0, 'filament_ch_2': 1},
                                'filament_feed right': {'filament_ch_1': 2, 'filament_ch_2': 3}}}}}})
                        return
                    if 'purifier' in self.path:
                        self.reply({'result': {'status': {'purifier': {'power_detected': '/no-cover/' not in self.path, 'mode': 0}}}})
                        return
                    if self.path.startswith('/u1/'):
                        owner.u1_queries += 1
                        state = 'printing' if '/busy/' in self.path else 'standby'
                    else:
                        state = 'printing'
                    machine_state = 3 if '/calibrating/' in self.path else (0 if state == 'standby' else 1)
                    status = {'print_stats': {'state': state}, 'webhooks': {'state': 'ready'}}
                    if 'machine_state_manager' in self.path:
                        status['machine_state_manager'] = {'main_state': machine_state}
                    self.reply({'result': {'status': status}})
                elif self.path.endswith('/printer/gcode/help'):
                    commands = ['T0', 'T1', 'T2', 'T3', 'PARK_EXTRUDER', 'PARK_EXTRUDER1', 'PARK_EXTRUDER2',
                                'PARK_EXTRUDER3', 'SET_HEATER_TEMPERATURE', 'FEED_AUTO', 'SET_PURIFIER', 'SET_PURIFIER_MODE',
                                'SET_PRINT_PREFERENCES']
                    self.reply({'result': {command: 'Mock capability' for command in commands}})
                elif self.path.endswith('/server/info'):
                    self.reply({'result': {'klippy_state': 'ready'}})
                else:
                    self.reply({'result': []})

            def do_POST(self):
                if '/slow/' in self.path:
                    deadline = time.monotonic() + 30
                    while owner.slow_release is not None and not owner.slow_release.exists() and time.monotonic() < deadline:
                        time.sleep(0.05)
                body = self.rfile.read(int(self.headers.get('Content-Length', '0')))
                if self.path.endswith('/server/files/upload'):
                    message = BytesParser(policy=default).parsebytes(
                        ('Content-Type: ' + self.headers['Content-Type'] + '\r\nMIME-Version: 1.0\r\n\r\n').encode() + body)
                    fields = {}
                    filename = ''
                    data = b''
                    for part in message.iter_parts():
                        name = part.get_param('name', header='content-disposition')
                        if part.get_filename():
                            filename = part.get_filename()
                            data = part.get_payload(decode=True)
                        else:
                            fields[name] = part.get_payload(decode=True).decode()
                    model = re.search(rb'^;\s*printer_model\s*=\s*([^\r\n]+)', data, re.MULTILINE)
                    walls = re.search(rb'^;\s*wall_loops\s*=\s*([^\r\n]+)', data, re.MULTILINE)
                    owner.events.append(dict(method='POST', path=self.path, filename=filename,
                                             fields=fields, bytes=len(data), has_u1=b'Snapmaker U1' in data,
                                             has_x400=b'Thinker X400' in data,
                                             wall_loops=walls.group(1).strip().strip(b'"').decode() if walls else None,
                                             forced_leveling=bool(re.search(rb'^SET_PRINT_AUTO_BED_LEVELING ENABLE=1\r?$', data, re.MULTILINE)),
                                             forced_timelapse=bool(re.search(rb'^SET_TIME_LAPSE_CAMERA ENABLE=1\r?$', data, re.MULTILINE)),
                                             printer_model=model.group(1).strip().strip(b'"').decode() if model else None))
                    self.reply({'item': {'path': filename, 'root': 'gcodes'}, 'action': 'create_file', 'print_started': False})
                else:
                    owner.events.append(dict(method='POST', path=self.path, body=json.loads(body)))
                    if self.path.endswith('/printer/gcode/script') and '/reject-options/' in self.path:
                        self.reply({'error': {'message': 'Mock rejects print preferences'}})
                    elif self.path.endswith('/printer/print/start') and '/reject-start/' in self.path:
                        self.reply({'result': {'state': 'error', 'message': 'Printer refused print start'}})
                    else:
                        self.reply({'result': 'ok'})

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def connections(self):
        base = 'http://127.0.0.1:' + str(self.server.server_address[1])
        return [dict(device_id='mock-x400', agent_id='orca', name='Mock X400', model='Thinker X400', host=base + '/x400'),
                dict(device_id='mock-u1', agent_id='snapmaker', name='Mock U1', model='797581801', host=base + '/u1')]

    def verify(self):
        assert not any(e['method'] == 'POST' and e['path'].startswith('/x400/') for e in self.events), 'Busy X400 received a mutation'
        uploads = [e for e in self.events if e['method'] == 'POST' and e['path'].endswith('/server/files/upload')]
        assert len(uploads) == 8, 'Expected six direct transfers and two successful background queue transfers'
        for upload in uploads:
            assert upload['path'].startswith('/u1/')
            assert upload['bytes'] > 100
            assert upload['filename'].startswith('orca-pod-plate-2-')
            assert upload['printer_model'] == 'Snapmaker U1', 'Wrong printer G-code uploaded'
            assert upload['wall_loops'] == '6', 'The uploaded G-code lost the U1 plate wall override'
            assert upload['fields'].get('print', 'false').lower() == 'false', 'Upload unexpectedly requested print start'
        start_attempts = [e for e in self.events if e['method'] == 'POST' and e['path'].endswith('/printer/print/start')]
        assert len(start_attempts) == 2, 'Expected one accepted start and one printer refusal'
        starts = [e for e in start_attempts if '/reject-start/' not in e['path']]
        assert len(starts) == 1 and starts[0]['path'].startswith('/u1/'), 'Start request routed incorrectly'
        assert starts[0]['body']['filename'] == uploads[2]['filename']
        assert not uploads[2]['forced_leveling'] and not uploads[2]['forced_timelapse'], 'Legacy start macros overrode the confirmed U1 options'
        configurations = [e for e in self.events if e['method'] == 'POST' and e['path'].endswith('/printer/gcode/script')]
        assert len(configurations) == 3, 'Expected accepted, rejected-options and rejected-start preprint configurations'
        script = configurations[0]['body']['script']
        assert 'CONFIG_EXTRUDER=3 MAP_EXTRUDER=1\n' in script
        assert 'SET_PRINT_USED_EXTRUDERS EXTRUDERS=1\n' in script
        assert 'BED_LEVEL=0' in script and 'FLOW_CALIBRATE=1' in script and 'TIME_LAPSE_CAMERA=0' in script
        assert not any('/changed/' in e['path'] for e in configurations), 'Stale filament mapping reached printer configuration'
        assert all('/reject-options/' not in e['path'] and '/changed/' not in e['path'] for e in starts)
        return self.events

    def close(self):
        self.server.shutdown()
        self.server.server_close()
