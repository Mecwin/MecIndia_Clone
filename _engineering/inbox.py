"""Optional same-origin RFQ receiver. Run behind HTTPS with a body limit and rate limits."""
import json
import os
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request
from starlette.datastructures import UploadFile
from starlette.concurrency import run_in_threadpool

root = Path(__file__).resolve().parents[1]
private = Path(os.environ['MECWIN_INBOX']).resolve()
if private == root or root in private.parents:
    raise RuntimeError('The inbox must be outside the document root')
private.mkdir(mode=0o700, parents=True, exist_ok=True)
if private.stat().st_mode & 0o077:
    raise RuntimeError('Use a private directory with mode 0700')
db = private / 'marketing.sqlite3'
origin = os.environ.get('MECWIN_ORIGIN', 'https://mecwinindia.com')
fields = {'topic','name','company','email','country','phone','industry','annual','prototype',
          'delivery','application','requirements','nda','scope'}
required = {'topic','name','company','country','email','application'}
topics = {urlsplit(x['url']).path.rstrip('/').split('/')[-1]
          for x in json.loads((root/'capabilities.json').read_text())['pages']} | {'other'}
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

with closing(sqlite3.connect(db)) as con:
    con.execute("""CREATE TABLE IF NOT EXISTS enquiries (
      reference TEXT PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
      recipient TEXT NOT NULL, details TEXT NOT NULL, quarantined_pdf BLOB,
      state TEXT DEFAULT 'new')""")

def record(data, attachment):
    ref = 'MW-' + secrets.token_hex(8).upper()
    with closing(sqlite3.connect(db)) as con, con:
        con.execute('INSERT INTO enquiries (reference,recipient,details,quarantined_pdf) VALUES (?,?,?,?)',
                    (ref,'marketing@mecwinindia.com',json.dumps(data),attachment))
    return ref

@app.get('/api/rfq/status')
def status():
    return {'accepting': True, 'service':'mecwin-rfq'}

@app.post('/api/rfq', status_code=201)
async def submit(request: Request):
    if request.headers.get('origin') != origin:
        raise HTTPException(403)
    length = request.headers.get('content-length','')
    if not length.isdigit() or not 0 < int(length) <= 5_050_000:
        raise HTTPException(413)
    if not request.headers.get('content-type','').startswith('multipart/form-data;'):
        raise HTTPException(415)
    async with request.form(max_files=1, max_fields=16, max_part_size=8000) as form:
        if form.get('website') or set(form) - fields - {'drawing','website'}:
            raise HTTPException(400)
        data = {}
        for field in fields:
            value = form.get(field,'')
            limit = 1500 if field in ('application','requirements') else 512 if field=='scope' else 140
            if not isinstance(value,str) or len(value)>limit:
                raise HTTPException(422)
            data[field] = value.strip()
        if any(not data[k] for k in required) or data['topic'] not in topics:
            raise HTTPException(422)
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',data['email']):
            raise HTTPException(422)
        attachment = None
        upload = form.get('drawing')
        if isinstance(upload,UploadFile) and upload.filename:
            attachment = await upload.read(5_000_001)
            if (len(attachment)>5_000_000 or upload.content_type!='application/pdf'
                or not attachment.startswith(b'%PDF-') or b'%%EOF' not in attachment[-1024:]):
                raise HTTPException(422)
        # Never execute, serve, parse, or trust a client filename. Scan before manual release.
        ref = await run_in_threadpool(record, data, attachment)
    return {'reference':ref}
