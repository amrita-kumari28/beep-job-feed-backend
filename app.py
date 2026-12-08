"""Small WSGI JSON API; no third-party runtime dependencies."""
import json
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server
import os
from jobfeed.feed import load, search

DATA = Path(__file__).resolve().parent / 'data' / 'jobs.json'


def application(environ, start_response):
    def respond(status, payload, extra=()):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        start_response(status, [('Content-Type', 'application/json; charset=utf-8'),
                                ('Content-Length', str(len(body))), *extra])
        return [body]

    if environ.get('PATH_INFO') != '/jobs':
        return respond('404 Not Found', {'error': 'Use GET /jobs'})
    if environ.get('REQUEST_METHOD') != 'GET':
        return respond('405 Method Not Allowed', {'error': 'GET required'}, [('Allow', 'GET')])
    params = parse_qs(environ.get('QUERY_STRING', ''), keep_blank_values=True)
    fresher = params.get('fresher_only', ['true'])[0].strip().lower()
    if fresher not in ('true', 'false'):
        return respond('400 Bad Request', {'error': 'fresher_only must be true or false'})
    return respond('200 OK', search(load(DATA), city=params.get('city', [None])[0],
                                    role_contains=params.get('q', [None])[0],
                                    fresher_only=fresher == 'true'))


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8000'))
    with make_server('0.0.0.0', port, application) as server:
        print(f'Serving on port {port}', flush=True)
        server.serve_forever()
