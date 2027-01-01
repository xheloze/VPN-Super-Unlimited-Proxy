#!/usr/bin/env python3
"""demo_server.py —— 本地 demo 看板服务（纯标准库，零依赖）
读取 docs/servers_full.json 与 docs/supx_alive.json，提供:
  /            看板页（demo.html）
  /api/nodes   全量节点 JSON（可按 region/service 过滤 ?region=US&service=supx_v20）
  /api/alive   测活 JSON
  /proxies.txt ready-to-use 文本（每行 host:port，供代理池工具直接消费）
用法: python tools/demo_server.py [port]
"""
import json, os, sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def load(name):
    p = os.path.join(ROOT, 'docs', name)
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype='application/json; charset=utf-8'):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == '/':
            p = os.path.join(HERE, 'demo.html')
            if os.path.exists(p):
                self._send(200, open(p, 'rb').read(), 'text/html; charset=utf-8')
            else:
                self._send(404, {'error': 'demo.html not found'})
        elif u.path == '/api/nodes':
            full = load('servers_full.json') or {}
            nodes = full.get('servers', []) + full.get('vip_servers', [])
            reg = (q.get('region') or [None])[0]
            svc = (q.get('service') or [None])[0]
            if reg:
                nodes = [n for n in nodes if n.get('_region') == reg.upper()]
            if svc:
                nodes = [n for n in nodes if any(s.get('id') == svc for s in n.get('services', []))]
            self._send(200, {'count': len(nodes), 'nodes': nodes})
        elif u.path == '/api/alive':
            self._send(200, load('supx_alive.json') or {'error': 'supx_alive.json missing'})
        elif u.path == '/proxies.txt':
            alive = (load('supx_alive.json') or {}).get('alive', [])
            lines = '
'.join('%s:%d' % (a['host'], a['port']) for a in alive)
            self._send(200, lines.encode('utf-8'), 'text/plain; charset=utf-8')
        else:
            self._send(404, {'error': 'not found', 'path': u.path})

    def log_message(self, fmt, *args):
        sys.stderr.write('[demo] ' + fmt % args + '\n')

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8899
    print('demo server on http://127.0.0.1:%d' % port)
    HTTPServer(('127.0.0.1', port), Handler).serve_forever()
