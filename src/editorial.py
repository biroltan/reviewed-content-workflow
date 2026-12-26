"""Offline editorial review queue. Export is a local artifact, never publication."""
from __future__ import annotations
from collections import Counter
from html import escape
import hashlib
import json
import re
import sqlite3
from urllib.parse import urlsplit

class ReviewError(ValueError):
    pass

def digest(value) -> str:
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def numbers(text: str) -> Counter:
    return Counter(re.findall(r'(?<!\w)\d+(?:[.,]\d+)*(?!\w)',text))

def validate_sources(sources: list[dict]) -> list[dict]:
    if not isinstance(sources,list) or not 1 <= len(sources) <= 10:
        raise ReviewError('One to ten sources are required')
    seen=set()
    for source in sources:
        if not isinstance(source,dict) or set(source) != {'id','url','text'} or any(not isinstance(source[k],str) for k in source):
            raise ReviewError('Invalid source schema')
        if not re.fullmatch(r'[a-z0-9_-]{1,40}',source['id']) or source['id'] in seen:
            raise ReviewError('Source IDs must be unique bounded labels')
        if any(ord(c)<33 for c in source['url']) or len(source['url'])>500:
            raise ReviewError('Invalid source URL')
        try:
            url=urlsplit(source['url'])
            if url.scheme!='https' or not url.hostname or url.username is not None or url.password is not None:
                raise ReviewError('Use an HTTPS reference without credentials')
        except ValueError as error:
            raise ReviewError('Invalid source URL') from error
        if not 1 <= len(source['text'].strip()) <= 20000:
            raise ReviewError('Invalid source text size')
        seen.add(source['id'])
    return sources

def validate_draft(sources: list[dict], title: str, body: str, evidence: list[dict]) -> None:
    validate_sources(sources)
    if not isinstance(title,str) or not 10 <= len(title.strip()) <= 120:
        raise ReviewError('Title must contain 10 to 120 characters')
    if not isinstance(body,str) or not 80 <= len(body.strip()) <= 20000:
        raise ReviewError('Body must contain 80 to 20000 characters')
    paragraphs=[re.sub(r'\s+',' ',x).strip().casefold() for x in body.split('\n\n') if len(x.strip())>=60]
    if len(paragraphs)!=len(set(paragraphs)):
        raise ReviewError('Duplicate paragraphs require revision')
    if not isinstance(evidence,list) or not 1 <= len(evidence) <= 20:
        raise ReviewError('Bounded source evidence is required')
    ledger={s['id']:s for s in sources}; supported=Counter()
    seen=set()
    for item in evidence:
        if not isinstance(item,dict) or set(item)!={'source_id','quote'} or not all(isinstance(v,str) for v in item.values()):
            raise ReviewError('Invalid evidence schema')
        if item['source_id'] not in ledger or not item['quote'].strip() or len(item['quote'])>2000 or item['quote'] not in ledger[item['source_id']]['text']:
            raise ReviewError('Evidence must be an exact source quote')
        identity=(item['source_id'],item['quote'])
        if identity in seen:
            raise ReviewError('Duplicate evidence is not additional support')
        seen.add(identity);supported.update(numbers(item['quote']))
    if numbers(title+'\n'+body)-supported:
        raise ReviewError('Draft contains unsupported or repeated numeric tokens')

class EditorialQueue:
    def __init__(self, connection: sqlite3.Connection | None = None):
        self.db=connection if connection is not None else sqlite3.connect(':memory:')
        self.db.row_factory=sqlite3.Row
        self.db.execute('''CREATE TABLE IF NOT EXISTS jobs (
            key TEXT PRIMARY KEY, topic TEXT NOT NULL, sources TEXT NOT NULL,
            title TEXT, body TEXT, evidence TEXT,
            state TEXT NOT NULL CHECK(state IN ('waiting_draft','waiting_review','approved','exported')),
            approval_hash TEXT, reviewer TEXT)''')

    def enqueue(self, topic: str, sources: list[dict]) -> tuple[str,bool]:
        validate_sources(sources)
        if not isinstance(topic,str) or not 1<=len(topic.strip())<=120:
            raise ReviewError('A bounded topic is required')
        canonical=sorted(sources,key=lambda s:s['id'])
        key=digest([topic.strip().casefold(),canonical])
        with self.db:
            cursor=self.db.execute('INSERT OR IGNORE INTO jobs VALUES(?,?,?,?,?,?,?,?,?)',
                (key,topic.strip(),json.dumps(canonical),None,None,None,'waiting_draft',None,None))
        return key,cursor.rowcount==1

    def get(self,key:str) -> dict:
        row=self.db.execute('SELECT * FROM jobs WHERE key=?',(key,)).fetchone()
        if row is None:raise ReviewError('Unknown job')
        return dict(row)

    def draft(self,key:str,title:str,body:str,evidence:list[dict]):
        row=self.get(key);validate_draft(json.loads(row['sources']),title,body,evidence)
        with self.db:
            self.db.execute("UPDATE jobs SET title=?,body=?,evidence=?,state='waiting_review',approval_hash=NULL,reviewer=NULL WHERE key=?",
                (title.strip(),body.strip(),json.dumps(evidence),key))

    @staticmethod
    def content_hash(row:dict) -> str:
        return digest([row['key'],row['sources'],row['title'],row['body'],row['evidence']])

    def approve(self,key:str,reviewer:str):
        row=self.get(key)
        if row['state']!='waiting_review' or not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>100:
            raise ReviewError('A current draft and reviewer label are required')
        validate_draft(json.loads(row['sources']),row['title'],row['body'],json.loads(row['evidence']))
        with self.db:
            self.db.execute("UPDATE jobs SET state='approved',approval_hash=?,reviewer=? WHERE key=?",(self.content_hash(row),reviewer,key))

    def export(self,key:str) -> str:
        row=self.get(key)
        if row['state'] not in {'approved','exported'} or row['approval_hash']!=self.content_hash(row):
            raise ReviewError('Current content is not approved')
        validate_draft(json.loads(row['sources']),row['title'],row['body'],json.loads(row['evidence']))
        paragraphs=''.join('<p>'+escape(p)+'</p>' for p in row['body'].split('\n\n'))
        sources=json.loads(row['sources'])
        citations=''.join('<li><a rel="noreferrer" href="'+escape(s['url'],quote=True)+'">'+escape(s['id'])+'</a></li>' for s in sources)
        html='<!doctype html><html lang="en"><meta charset="utf-8"><title>'+escape(row['title'])+'</title><h1>'+escape(row['title'])+'</h1>'+paragraphs+'<h2>Source references</h2><ul>'+citations+'</ul><p>Local reviewed demo artifact. Not published to a CMS.</p></html>'
        with self.db:self.db.execute("UPDATE jobs SET state='exported' WHERE key=?",(key,))
        return html
