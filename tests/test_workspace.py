"""HTML/asset acceptance without runtime initialisation or model calls."""
import json
from html.parser import HTMLParser

from doclens.web import create_app


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []
    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ('href', 'src') and value and value.startswith('/static/'):
                self.paths.append(value)


def test_pages_and_runtime_assets_never_build_answer_service():
    def forbidden_factory():
        raise AssertionError('Page viewing must not initialise generation')
    app = create_app({'TESTING': True}, service_factory=forbidden_factory)
    client = app.test_client()
    for route in ('/', '/collection'):
        response = client.get(route)
        assert response.status_code == 200
        parser = Assets()
        parser.feed(response.get_data(as_text=True))
        assert parser.paths
        for path in parser.paths:
            assert client.get(path).status_code == 200, path
    assert app.extensions['doclens'].instance is None
    module = client.get('/static/answer-contract.mjs')
    assert module.status_code == 200 and 'javascript' in module.content_type
    font = client.get('/static/design/assets/fonts/manrope.woff2')
    assert font.status_code == 200 and len(font.data) > 1000
    assert client.get('/static/design/assets/fonts/manrope-OFL.txt').status_code == 200


def test_workspace_starts_empty_and_uses_mounted_api_url():
    app = create_app({'TESTING': True})
    html = app.test_client().get('/', environ_overrides={'SCRIPT_NAME': '/doclens'}).get_data(as_text=True)
    assert 'data-endpoint="/doclens/api/ask"' in html
    assert 'Show example answer' not in html and 'id="scenario"' not in html
    assert 'Authored example' not in html and 'No questions sent' not in html
    assert 'aria-describedby="question-help validation"' in html
    assert 'id="response" class="card answer-card" hidden' in html
    assert 'Live generation unverified' in html
    assert 'id="question" maxlength="1000" required disabled' in html


def test_collection_uses_pinned_manifest_and_handles_missing_setup(tmp_path):
    client = create_app({'TESTING': True}).test_client()
    html = client.get('/collection').get_data(as_text=True)
    assert 'docs/patterns/appfactories.rst' in html and '3.1.2' in html
    assert 'LICENSE.txt' not in html
    missing = create_app({'TESTING': True, 'DOCLENS_PROJECT_ROOT': str(tmp_path)})
    assert missing.test_client().get('/').status_code == 200
    assert 'Collection metadata is unavailable' in missing.test_client().get('/collection').get_data(as_text=True)
    assert missing.extensions['doclens'].instance is None


def test_manifest_text_is_escaped_and_unsafe_urls_are_not_linked(tmp_path):
    folder = tmp_path / 'docs/corpus'
    folder.mkdir(parents=True)
    manifest = {'name': 'test', 'release': '<script>alert(1)</script>', 'commit': 'commit',
                'files': [{'kind': 'documentation', 'id': '<img src=x onerror=alert(1)>',
                           'source_url': 'https://example.org/source'}]}
    path = folder / 'flask.json'
    path.write_text(json.dumps(manifest), encoding='utf-8')
    client = create_app({'TESTING': True, 'DOCLENS_PROJECT_ROOT': str(tmp_path)}).test_client()
    html = client.get('/collection').get_data(as_text=True)
    assert '&lt;script&gt;' in html and '&lt;img' in html
    assert '<script>alert' not in html and '<img src=x' not in html
    manifest['files'][0]['source_url'] = 'javascript:alert(1)'
    path.write_text(json.dumps(manifest), encoding='utf-8')
    html = client.get('/collection').get_data(as_text=True)
    assert 'Collection metadata is unavailable' in html and 'javascript:' not in html
