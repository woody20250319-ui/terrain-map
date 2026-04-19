#!/usr/bin/env python3
"""Overpass API proxy with caching - avoids browser CORS/rate-limit issues"""
import http.server
import json
import os
import time
import urllib.request
import urllib.parse
import hashlib

PORT = 8091
CACHE_DIR = '/tmp/overpass_cache'
CACHE_TTL = 3600  # 1 hour cache

os.makedirs(CACHE_DIR, exist_ok=True)

ENDPOINTS = [
    'https://overpass.kumi.systems/api/interpreter',
    'https://lz4.overpass-api.de/api/interpreter',
    'https://z.overpass-api.de/api/interpreter',
    'https://overpass-api.de/api/interpreter',
    'https://overpass.osm.ch/api/interpreter',
]

class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode('utf-8')
        params = urllib.parse.parse_qs(body)
        query = params.get('data', [''])[0]

        if not query:
            self.send_json({'error': 'no query'}, 400)
            return

        # Check cache
        cache_key = hashlib.md5(query.encode()).hexdigest()
        cache_file = os.path.join(CACHE_DIR, cache_key + '.json')
        if os.path.exists(cache_file):
            age = time.time() - os.path.getmtime(cache_file)
            if age < CACHE_TTL:
                with open(cache_file) as f:
                    data = f.read()
                self.send_json_str(data, from_cache=True)
                print(f'[CACHE HIT] {cache_key} (age={age:.0f}s)')
                return

        # Try each endpoint
        last_err = None
        for endpoint in ENDPOINTS:
            try:
                print(f'[TRY] {endpoint} ...')
                req = urllib.request.Request(
                    endpoint,
                    data=urllib.parse.urlencode({'data': query}).encode(),
                    headers={'User-Agent': 'TerrainMapTool/1.0'}
                )
                resp = urllib.request.urlopen(req, timeout=180)
                data = resp.read().decode('utf-8')
                # Validate JSON
                json.loads(data)
                # Cache it
                with open(cache_file, 'w') as f:
                    f.write(data)
                print(f'[OK] {endpoint} -> {len(data)} bytes')
                self.send_json_str(data)
                return
            except Exception as e:
                last_err = str(e)
                print(f'[FAIL] {endpoint}: {e}')
                continue

        self.send_json({'error': f'All endpoints failed: {last_err}'}, 502)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors()
        self.end_headers()

    def send_json(self, obj, code=200):
        self.send_response(code)
        self.send_cors()
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def send_json_str(self, s, from_cache=False):
        self.send_response(200)
        self.send_cors()
        self.send_header('Content-Type', 'application/json')
        if from_cache:
            self.send_header('X-Cache', 'HIT')
        self.end_headers()
        self.wfile.write(s.encode())

    def send_cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def log_message(self, fmt, *args):
        pass  # suppress default logging

if __name__ == '__main__':
    server = http.server.HTTPServer(('0.0.0.0', PORT), ProxyHandler)
    print(f'Overpass proxy running on :{PORT}, cache={CACHE_DIR}')
    server.serve_forever()
