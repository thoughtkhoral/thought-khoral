"""PKCE and read-only catalog/default requests to the local fixture stack."""
import base64
import hashlib
from html.parser import HTMLParser
import http.client
from http.cookies import SimpleCookie
import json
import re
import secrets
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit

from .gates import require
from .window import CODEX_AGENT, FIXTURE_ROOM

FIXTURE_ACTORS = {'alice', 'bob'}
REALM = '/realms/thought-khoral'
OIDC = REALM + '/protocol/openid-connect'
CLIENT = 'thought-khoral-workspace'
LIMIT = 512 * 1024


def _origin(value):
    url = urlsplit(value)
    require(url.scheme == 'http' and url.hostname in {'localhost', '127.0.0.1'} and
            url.port is not None and url.username is None and url.password is None and
            not any((url.path, url.query, url.fragment)), 'fixture origin must be loopback HTTP')
    return url


def _request(origin, path, timeout, *, fields=None, headers=None):
    require(path.startswith('/') and not path.startswith('//'), 'invalid local request path')
    connection = http.client.HTTPConnection(origin.hostname, origin.port, timeout=timeout())
    try:
        headers = dict(headers or {})
        if fields is None:
            connection.request('GET', path, headers=headers)
        else:
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
            connection.request('POST', path, urlencode(fields), headers=headers)
        response = connection.getresponse()
        body = response.read(LIMIT + 1)
        require(len(body) <= LIMIT, 'fixture response too large')
        return response.status, response.headers, body
    finally:
        connection.close()


class LoginForm(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.actions = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == 'form' and fields.get('id') == 'kc-form-login':
            self.actions.append(fields.get('action'))


class CatalogProbe:
    def __init__(self, keycloak_url, ui_url, fixture_passwords):
        require(fixture_passwords.keys() == FIXTURE_ACTORS and
                all(isinstance(value, str) and value for value in fixture_passwords.values()),
                'two fixture passwords required')
        self.keycloak = _origin(keycloak_url)
        self.ui = _origin(ui_url)
        self.passwords = fixture_passwords
        self.redirect_uri = ui_url + '/'

    def _token(self, actor, timeout):
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
        state = secrets.token_urlsafe(24)
        query = urlencode({'client_id': CLIENT, 'code_challenge': challenge, 'code_challenge_method': 'S256',
                           'redirect_uri': self.redirect_uri, 'response_type': 'code',
                           'scope': 'openid profile', 'state': state})
        status, headers, body = _request(self.keycloak, f'{OIDC}/auth?{query}', timeout)
        require(status == 200, 'fixture login form unavailable')
        form = LoginForm(body.decode())
        require(len(form.actions) == 1 and form.actions[0], 'expected one fixture login form')
        action = urlsplit(urljoin(self.keycloak.geturl(), form.actions[0]))
        require(action.scheme == self.keycloak.scheme and action.netloc == self.keycloak.netloc and
                action.path == REALM + '/login-actions/authenticate' and not action.fragment,
                'unexpected fixture login action')
        cookies = SimpleCookie()
        for value in headers.get_all('Set-Cookie', []):
            cookies.load(value)
        cookie_header = '; '.join(morsel.OutputString().split(';', 1)[0] for morsel in cookies.values())
        target = action.path + ('?' + action.query if action.query else '')
        status, headers, _ = _request(self.keycloak, target, timeout, headers={'Cookie': cookie_header},
                                      fields={'username': actor, 'password': self.passwords[actor], 'credentialId': ''})
        require(status in {302, 303}, 'fixture login failed')
        redirect = urlsplit(headers.get('Location', ''))
        params = parse_qs(redirect.query)
        require(redirect.scheme == self.ui.scheme and redirect.netloc == self.ui.netloc and
                redirect.path == '/' and not redirect.fragment and params.get('state') == [state] and
                len(params.get('code', [])) == 1, 'unexpected fixture callback or PKCE state')
        status, _, body = _request(self.keycloak, f'{OIDC}/token', timeout,
                                   fields={'client_id': CLIENT, 'grant_type': 'authorization_code',
                                           'code_verifier': verifier, 'code': params['code'][0],
                                           'redirect_uri': self.redirect_uri})
        require(status == 200, 'fixture token exchange failed')
        token = json.loads(body).get('access_token')
        require(isinstance(token, str) and 0 < len(token) < 16384 and all(33 <= ord(c) <= 126 for c in token),
                'fixture token missing or malformed')
        return token

    def read(self, actor, timeout, *, room=FIXTURE_ROOM):
        require(actor in FIXTURE_ACTORS, 'unexpected fixture actor')
        require(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', room), 'invalid fixture room')
        token = self._token(actor, timeout)
        prefix = f'/api/agent-conversations/v1/rooms/{room}/agents/{CODEX_AGENT}'
        results = []
        for endpoint in ('models', 'defaults'):
            status, headers, body = _request(self.ui, f'{prefix}/{endpoint}', timeout,
                                             headers={'Authorization': f'Bearer {token}', 'Origin': self.ui.geturl()})
            require(status == 200, 'authenticated catalog/default request failed')
            results.append((status, headers.get('Content-Type', ''), headers.get('Cache-Control', ''), json.loads(body)))
        return tuple(results)
