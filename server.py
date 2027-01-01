"""Read-only local API. Expose only the research assets and bounded experiments."""
from urllib.parse import parse_qsl
import json
from lab import ROOT,run,OPTIONS

PAGES = ('idea','poc','thesis','references','knowledge','future')
ASSETS = {'/style.css':'text/css','/app.js':'text/javascript',
          '/index.html':'text/html'}
ROUTES = {'/','/map'} | {'/'+p+'/'+s for p in OPTIONS for s in PAGES}

def app(env,start_response):
    path = env['PATH_INFO']
    status, mime, body = '200 OK','application/json',b'{"ok":true}'
    if env['REQUEST_METHOD'] not in ('GET','HEAD'):
        status,body = '405 Method Not Allowed',b'{"error":"Read only"}'
    elif path in ROUTES or path in ASSETS:
        key = '/index.html' if path in ROUTES else path
        mime,body = ASSETS[key],(ROOT/'public'/key[1:]).read_bytes()
    elif path in {'/api/'+project for project in OPTIONS}:
        try:
            raw = env.get('QUERY_STRING','')
            args = parse_qsl(raw,keep_blank_values=True,strict_parsing=True,max_num_fields=5) if raw else []
            result = run(path.split('/')[-1],tuple(sorted(args)))
        except ValueError:
            status,body = '400 Bad Request',b'{"error":"Unsupported settings"}'
        else:
            body = json.dumps(result,allow_nan=False).encode()
    elif path!='/health':
        status,body = '404 Not Found',b'{"error":"Unknown route"}'
    start_response(status,[('Content-Type',mime+'; charset=utf-8'),('Content-Length',str(len(body))),
                           ('X-Content-Type-Options','nosniff'),('Cache-Control','no-store'),
                           ('Referrer-Policy','no-referrer'),
                           ('Content-Security-Policy',"default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")])
    return [] if env['REQUEST_METHOD']=='HEAD' else [body]
