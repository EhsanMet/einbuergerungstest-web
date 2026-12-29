"""Helpers for talking to the BAMF Oracle APEX test app (stdlib only)."""
import html as H
import http.cookiejar
import json
import re
import urllib.parse
import urllib.request

BASE = 'https://oet.bamf.de/ords/oetut/'
UA = {'User-Agent': 'Mozilla/5.0'}


class Session:
    def __init__(self):
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.op.addheaders = list(UA.items())

    def _open(self, rel, data=None):
        import time
        for attempt in range(6):
            try:
                return self.op.open(BASE + rel, data, timeout=30).read()
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(2 * (attempt + 1))

    def get(self, rel, binary=False):
        d = self._open(rel)
        return d if binary else d.decode('utf-8', 'replace')

    def post(self, rel, data):
        return self._open(rel, urllib.parse.urlencode(data).encode()).decode('utf-8', 'replace')


def hidden(html, name):
    m = re.search(r'name="%s" value="([^"]*)"' % name, html)
    return m.group(1) if m else ''


def submit_form(sess, html, step, request, items):
    """Submit the APEX page form with given items {name: value}."""
    action = re.search(r'<form action="([^"]+)"', html).group(1)
    prot = re.search(r'id="pPageItemsProtected" value="([^"]*)"', html).group(1)
    salt = re.search(r'value="([^"]*)" id="pSalt"', html).group(1)
    data = {
        'p_flow_id': '514', 'p_flow_step_id': str(step),
        'p_instance': hidden(html, 'p_instance'),
        'p_page_submission_id': hidden(html, 'p_page_submission_id'),
        'p_request': request, 'p_reload_on_submit': 'A',
    }
    data.update(items)
    data['p_json'] = json.dumps({
        'pageItems': {'itemsToSubmit': [{'n': k, 'v': v} for k, v in items.items()],
                      'protected': H.unescape(prot), 'rowVersion': '', 'formRegionChecksums': []},
        'salt': salt})
    return sess.post(action, data)


def start(bundesland='13'):
    s = Session()
    h = s.get('f?p=514:1')
    return s, submit_form(s, h, 1, 'SUBMIT', {'P1_BUL_ID': bundesland})
