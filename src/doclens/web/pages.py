"""HTML boundary. Reading page metadata never initialises the answer service."""
import json
from pathlib import Path
from urllib.parse import urlsplit

from flask import Blueprint, current_app, render_template

pages = Blueprint('pages', __name__)


def collection_metadata():
    path = Path(current_app.config['DOCLENS_PROJECT_ROOT']) / 'docs/corpus/flask.json'
    try:
        manifest = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(manifest, dict) or not all(
            isinstance(manifest.get(key), str) and manifest[key]
            for key in ('name', 'release', 'commit')
        ) or not isinstance(manifest.get('files'), list):
            raise ValueError('Invalid collection metadata')
        documents = []
        for entry in manifest['files']:
            if not isinstance(entry, dict):
                raise ValueError('Invalid file metadata')
            if entry.get('kind') != 'documentation':
                continue
            document_id, source = entry.get('id'), entry.get('source_url')
            if not isinstance(document_id, str) or not document_id or not isinstance(source, str):
                raise ValueError('Invalid source metadata')
            url = urlsplit(source)
            if url.scheme != 'https' or not url.hostname or url.username or url.password:
                raise ValueError('Unsafe source URL')
            documents.append({'id': document_id, 'source_url': source})
        if not documents:
            raise ValueError('No documentation in manifest')
        return {key: manifest[key] for key in ('name', 'release', 'commit')} | {'documents': documents}
    except (OSError, ValueError, TypeError, KeyError):
        current_app.logger.warning('Collection metadata unavailable')
        return None


@pages.get('/')
def workspace():
    return render_template('workspace.html', collection=collection_metadata(), current_page='workspace')


@pages.get('/collection')
def collection():
    return render_template('collection.html', collection=collection_metadata(), current_page='collection')
