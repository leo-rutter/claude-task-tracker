#!/usr/bin/env python3
"""
Leo's Task Tracker — Local Server
Serves the HTML app and persists tasks to tasks.json.
Run: python3 server.py
Then open: http://localhost:7842
"""

import http.server
import json
import os
from pathlib import Path

PORT = 7842
BASE = Path(__file__).parent
TASKS_FILE = BASE / 'tasks.json'
HTML_FILE = BASE / 'task-tracker.html'


class Handler(http.server.BaseHTTPRequestHandler):

    # ── CORS pre-flight ───────────────────────────────────────────────────────
    def do_OPTIONS(self):
        self._send(200)

    # ── GET ───────────────────────────────────────────────────────────────────
    def do_GET(self):
        if self.path in ('/', '/task-tracker.html'):
            self._send(200, HTML_FILE.read_bytes(), 'text/html; charset=utf-8')
        elif self.path == '/api/tasks':
            data = TASKS_FILE.read_text() if TASKS_FILE.exists() else '[]'
            self._send(200, data.encode(), 'application/json')
        else:
            self._send(404, b'Not found')

    # ── POST ──────────────────────────────────────────────────────────────────
    def do_POST(self):
        if self.path == '/api/tasks':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            try:
                parsed = json.loads(body)
                TASKS_FILE.write_text(json.dumps(parsed, indent=2, ensure_ascii=False))
                self._send(200, b'{"ok":true}', 'application/json')
            except (json.JSONDecodeError, OSError) as e:
                self._send(400, json.dumps({'error': str(e)}).encode(), 'application/json')
        else:
            self._send(404, b'Not found')

    # ── helpers ───────────────────────────────────────────────────────────────
    def _send(self, code, body=b'', content_type='application/json'):
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass  # keep terminal quiet


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    if not TASKS_FILE.exists():
        TASKS_FILE.write_text('[]')

    print(f'\n  Task Tracker  →  http://localhost:{PORT}\n')
    print('  Opening in your browser…')
    print('  Press Ctrl+C to stop.\n')

    with http.server.HTTPServer(('localhost', PORT), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\n  Server stopped.')
