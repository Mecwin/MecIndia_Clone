import os
import sqlite3
import tempfile
from fastapi.testclient import TestClient

with tempfile.TemporaryDirectory() as directory:
    os.environ['MECWIN_INBOX'] = directory
    import inbox
    api = TestClient(inbox.app)
    assert api.get('/api/rfq/status').json()['accepting']
    data = dict(topic='ai-development',name='Example',email='test@example.com',company='Sample',
                country='India',application='Pump monitoring')
    def send(fields, pdf=None, origin=inbox.origin):
        parts = {k:(None,v) for k,v in fields.items()}
        if pdf:
            parts['drawing'] = ('plan.pdf',pdf,'application/pdf')
        return api.post('/api/rfq',headers={'Origin':origin},files=parts)
    assert send(data,origin='https://example.org').status_code==403
    assert send(data | dict(website='bot')).status_code==400
    assert send(data | dict(email='invalid')).status_code==422
    assert send(data,b'fake').status_code==422
    assert send(data,b'X'*5100000).status_code==413
    assert send(data | dict(topic='public-sector',scope='X'*513)).status_code==422
    assert send(data | dict(topic='public-sector',scope='Motors, engineering, IT equipment')).status_code==201
    assert send(data | dict(topic='it-equipment',scope='Equipment supply only')).status_code==201
    assert send(data | dict(topic='digital', scope='IT equipment & GPU servers, Skill development & training')).status_code==201
    assert send(data | dict(topic='skill-development')).status_code==201
    assert send(data | dict(topic='defence-psu-software')).status_code==201
    assert send(data).status_code==201
    assert send(data,b'%PDF-1.4\n%%EOF').status_code==201
    with sqlite3.connect(inbox.db) as conn:
        assert conn.execute('select count(*),count(quarantined_pdf) from enquiries').fetchone()==(7,1)
    print('RFQ tests passed')
