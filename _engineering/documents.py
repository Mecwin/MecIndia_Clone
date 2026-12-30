"""Technical download records. A printed reference alone does not establish release status."""
from html import escape
from pathlib import Path
import json
from urllib.parse import quote

REGISTER = json.loads(Path(__file__).with_name('document-register.json').read_text())


def note(file, title):
    record = REGISTER.get(file)
    if not record:
        return ''
    text = ' · '.join(filter(None, [f"{record['pages']} pages", record['reference']]))
    topic = 'controllers' if 'Controller' in file else 'resources'
    subject = quote('Document revision and destination requirements for '+title, safe='')
    return f'''<div class="doc-note"><span>{escape(text)}</span>
    <a href="{escape(record['product'])}">{escape(record['label'])}</a>
    <a href="/rfq/?topic={topic}&amp;product={subject}">Confirm edition</a></div>'''


def metadata(file, site):
    record = REGISTER.get(file)
    if not record:
        return {}
    value = {'numberOfPages': record['pages'], 'about': {'@id': site+record['product']}}
    if record['reference']:
        value['identifier'] = record['reference']
    return value
