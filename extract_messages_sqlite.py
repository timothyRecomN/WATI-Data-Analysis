import argparse
import hashlib
import json
import os
import random
import sqlite3
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
BASE = 'https://live-mt-server.wati.io/api/ext/v3'
PAGE_SIZE = 100

class StopRun(Exception):
    pass

class ConversationError(Exception):
    pass

def retry_delay(value, attempt):
    if value:
        try:
            return max(1, float(value))
        except ValueError:
            try:
                return max(1, (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds())
            except (ValueError, TypeError, OverflowError):
                pass
    return min(120, 2 ** attempt) + random.random()

def get_page(session, cid, page):
    url = f'{BASE}/conversations/{quote(cid, safe="")}/messages'
    for attempt in range(6):
        try:
            r = session.get(url, params={'page_number': page, 'page_size': PAGE_SIZE},
                            timeout=(10, 90), allow_redirects=False)
        except (requests.Timeout, requests.ConnectionError):
            if attempt == 5:
                raise StopRun('Network retries exhausted; rerun to resume.') from None
            delay = retry_delay(None, attempt)
        except requests.RequestException:
            raise StopRun('Unexpected request error; check connection.') from None
        else:
            if r.status_code == 200:
                try:
                    data = r.json()
                    rows = data['message_list']
                    if not isinstance(rows, list) or any(not isinstance(x, dict) for x in rows):
                        raise ValueError()
                    if data.get('page_number') != page:
                        raise ValueError()
                    return rows
                except (ValueError, KeyError, TypeError):
                    raise StopRun('Unexpected response schema; inspect locally before resuming.') from None
            if r.status_code in (400, 404):
                raise ConversationError(f'HTTP {r.status_code}')
            if r.status_code not in (408, 429) and not 500 <= r.status_code <= 599:
                raise StopRun(f'HTTP {r.status_code}; check permissions, quota or configuration.')
            if attempt == 5:
                raise StopRun(f'HTTP {r.status_code}; retries exhausted. Resume later.')
            delay = retry_delay(r.headers.get('Retry-After'), attempt)
        if delay > 300:
            raise StopRun(f'Server requested a long wait ({delay:.0f}s); resume after that interval.')
        print(f'Temporary error; retrying in {delay:.1f}s', flush=True)
        time.sleep(delay)
    raise StopRun('Retry limit reached.')

def init(db):
    db.executescript('''
    PRAGMA foreign_keys=ON;
    PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY, contact_id TEXT, contact_name TEXT,
        channel_type TEXT, started_date TEXT, last_updated TEXT, raw_json TEXT NOT NULL,
        state TEXT NOT NULL DEFAULT 'pending', next_page INTEGER NOT NULL DEFAULT 1,
        last_error TEXT
    );
    CREATE TABLE IF NOT EXISTS messages (
        source_conversation_id TEXT NOT NULL REFERENCES conversations(id),
        message_key TEXT NOT NULL, id TEXT, conversation_id TEXT, text TEXT,
        type TEXT, timestamp TEXT, owner TEXT, status TEXT, assigned_id TEXT,
        operator_name TEXT, failed_detail TEXT, local_message_id TEXT,
        created TEXT, ticket_id TEXT, event_type TEXT, raw_json TEXT NOT NULL,
        PRIMARY KEY(source_conversation_id, message_key)
    );
    CREATE TABLE IF NOT EXISTS pages (
        conversation_id TEXT NOT NULL REFERENCES conversations(id),
        page_number INTEGER NOT NULL, fingerprint TEXT NOT NULL,
        PRIMARY KEY(conversation_id, page_number)
    );
    ''')

def scalar(v):
    return None if v is None else v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

def canonical(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def seed(db):
    with (ROOT / 'data/raw/conversations.json').open(encoding='utf-8-sig') as f:
        rows = json.load(f)
    if not isinstance(rows, list) or any(not isinstance(r, dict) or not r.get('id') for r in rows):
        raise StopRun('Invalid conversation list or missing ID.')
    fields = ('id','contact_id','contact_name','channel_type','started_date','last_updated')
    with db:
        db.executemany('INSERT OR IGNORE INTO conversations (id,contact_id,contact_name,channel_type,started_date,last_updated,raw_json) VALUES (?,?,?,?,?,?,?)',
                       [tuple(scalar(r.get(k)) for k in fields)+(canonical(r),) for r in rows])

FIELDS = ('id','conversation_id','text','type','timestamp','owner','status','assigned_id','operator_name','failed_detail','local_message_id','created','ticket_id','event_type')

def save_page(db, cid, page, rows):
    keys = ['id:'+scalar(r['id']) if r.get('id') else 'hash:'+hashlib.sha256(canonical(r).encode()).hexdigest() for r in rows]
    fingerprint = hashlib.sha256(canonical(sorted(keys)).encode()).hexdigest()
    if rows and db.execute('SELECT 1 FROM pages WHERE conversation_id=? AND fingerprint=? AND page_number<>?', (cid,fingerprint,page)).fetchone():
        raise ConversationError('Repeated page; pagination needs review')
    with db:
        db.executemany('INSERT OR REPLACE INTO messages (source_conversation_id,message_key,'+','.join(FIELDS)+',raw_json) VALUES ('+','.join(['?']*(len(FIELDS)+3))+')',
                       [(cid,key)+tuple(scalar(r.get(k)) for k in FIELDS)+(canonical(r),) for key,r in zip(keys,rows)])
        db.execute('INSERT OR REPLACE INTO pages VALUES (?,?,?)',(cid,page,fingerprint))
        db.execute('UPDATE conversations SET next_page=?,state=?,last_error=NULL WHERE id=?', (page+1,'pending' if rows else 'completed',cid))

def summary(db):
    counts = dict(db.execute('SELECT state,COUNT(*) FROM conversations GROUP BY state'))
    print('Progress:', counts, '| Messages:', db.execute('SELECT COUNT(*) FROM messages').fetchone()[0], flush=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--limit', type=int, help='Maximum conversations attempted this run')
    p.add_argument('--retry-failed', action='store_true')
    p.add_argument('--status', action='store_true')
    args = p.parse_args()
    if args.limit is not None and args.limit < 1:
        p.error('--limit must be positive')
    (ROOT/'data').mkdir(exist_ok=True)
    db = sqlite3.connect(ROOT/'data/wati.db')
    try:
        init(db)
        if args.status:
            summary(db); return
        load_dotenv(ROOT/'.env')
        key = os.getenv('WATI_API_KEY')
        if not key:
            raise StopRun('WATI_API_KEY is missing.')
        seed(db)
        if args.retry_failed:
            with db:
                db.execute("UPDATE conversations SET state='pending' WHERE state='failed'")
        pending = db.execute("SELECT id,next_page FROM conversations WHERE state='pending' ORDER BY rowid").fetchall()
        if args.limit is not None:
            pending = pending[:args.limit]
        summary(db)
        start = time.monotonic()
        with requests.Session() as session:
            session.headers.update({'Authorization':f'Bearer {key}','Accept':'application/json'})
            for i,(cid,page) in enumerate(pending,1):
                try:
                    while True:
                        rows = get_page(session,cid,page)
                        save_page(db,cid,page,rows)
                        time.sleep(0.5)
                        if not rows:
                            break
                        page += 1
                except ConversationError as e:
                    with db:
                        db.execute("UPDATE conversations SET state='failed',last_error=? WHERE id=?",(str(e),cid))
                    print(f'Conversation failed: {e}', flush=True)
                eta = (time.monotonic()-start)/i*(len(pending)-i)/3600
                print(f'Attempted {i}/{len(pending)} | ETA this run: {eta:.2f} h', flush=True)
                if i % 25 == 0:
                    summary(db)
        summary(db)
    except (StopRun, KeyboardInterrupt) as e:
        print(str(e) or 'Stopped by user. Saved pages retained.', flush=True)
        summary(db)
    finally:
        db.close()

if __name__ == '__main__':
    main()
