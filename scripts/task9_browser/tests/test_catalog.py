from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import unittest
from urllib.parse import parse_qs, urlsplit

from scripts.task9_browser.catalog import CatalogProbe
from scripts.task9_browser.gates import GateError


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, status, data=b'', headers=None):
        self.send_response(status)
        for key,value in (headers or {}).items():
            self.send_header(key,value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path)
        if path.path.endswith('/auth'):
            query = parse_qs(path.query)
            self.server.authorization = query
            address = 'http://example.invalid/' if self.server.redirect else '/realms/thought-khoral/login-actions/authenticate'
            self.reply(200, f'<form id="kc-form-login" action="{address}"></form>'.encode(), {'Set-Cookie':'AUTH_SESSION_ID=fixture; Path=/'})
        else:
            self.server.catalog_requests.append((path.path,self.headers.get('Authorization')))
            self.reply(200,b'{"fixture":true}',{'Cache-Control':'no-store','Content-Type':'application/json'})

    def do_POST(self):
        fields = parse_qs(self.rfile.read(int(self.headers['Content-Length'])).decode())
        if self.path.endswith('/authenticate'):
            self.server.login_actor = fields['username'][0]
            self.server.cookie = self.headers.get('Cookie')
            auth = self.server.authorization
            state = auth['state'][0] if not self.server.bad_state else 'wrong'
            self.reply(302, headers={'Location': auth['redirect_uri'][0]+'?code=fixture&state='+state})
        elif self.path.endswith('/token'):
            self.server.exchange = fields
            self.reply(200, json.dumps({'access_token':'fixture-token','expires_in':60}).encode())
        else:
            self.reply(404)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(('127.0.0.1',0),Fixture)
        self.server.redirect = False
        self.server.bad_state = False
        self.server.catalog_requests = []
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        origin = f'http://127.0.0.1:{self.server.server_port}'
        self.probe = CatalogProbe(origin,origin,{'alice':'fixture-alice','bob':'fixture-bob'})

    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()

    def test_catalog_and_defaults_are_read_only_authenticated_requests(self):
        models, defaults = self.probe.read('alice', lambda: 3)
        self.assertEqual((models[0],defaults[0]),(200,200))
        self.assertEqual(self.server.login_actor,'alice')
        self.assertEqual(self.server.cookie,'AUTH_SESSION_ID=fixture')
        self.assertEqual(self.server.authorization['code_challenge_method'],['S256'])
        self.assertTrue(self.server.exchange['code_verifier'][0])
        self.assertEqual([path.split('/')[-1] for path,_ in self.server.catalog_requests],['models','defaults'])
        self.assertEqual({auth for _,auth in self.server.catalog_requests},{'Bearer fixture-token'})

    def test_never_sends_credentials_to_an_external_action_or_trusts_wrong_callback(self):
        self.server.redirect = True
        with self.assertRaises(GateError):
            self.probe.read('alice',lambda: 3)
        self.assertFalse(hasattr(self.server,'login_actor'))
        self.server.redirect = False
        self.server.bad_state = True
        with self.assertRaises(GateError):
            self.probe.read('bob',lambda: 3)
        self.assertFalse(hasattr(self.server,'exchange'))
        self.assertFalse(self.server.catalog_requests)
