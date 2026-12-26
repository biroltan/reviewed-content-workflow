"""Conservative local release-file checks; prints locations, never matching values."""
import ast
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
EXCLUDED={'.git','output','__pycache__','.venv','var'}
TOKEN=re.compile(r'(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')
INTERNAL=re.compile(r'(?i)[a-z]:[\\/](?:users|wamp64|inetpub)[\\/]')
EMAIL=re.compile(r'\b[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,128}\.[A-Za-z]{2,16}\b')
ALLOWED_EMAILS={'biroltan@biroltan.com'}
ALLOWED_EXT={'.py','.php','.md','.yml','.yaml','.json','.eml','.png','.jpg','.example'}

def inspect():
    findings=[];count=0
    for path in sorted(ROOT.rglob('*')):
        rel=path.relative_to(ROOT)
        if any(x in EXCLUDED for x in rel.parts):continue
        if path.is_symlink():findings.append((str(rel),'symlink'));continue
        if not path.is_file():continue
        count+=1
        if path.name=='.env' or path.suffix.lower() in {'.sql','.sqlite','.db','.log','.key','.pem','.zip','.csv','.xlsx'}:
            findings.append((str(rel),'sensitive file type'));continue
        if path.name not in {'.gitignore','.gitattributes','LICENSE','LICENSE.md'} and path.suffix.lower() not in ALLOWED_EXT:
            findings.append((str(rel),'unapproved file type'));continue
        if path.suffix.lower() in {'.png','.jpg'}:continue  # Visual review is a separate mandatory preparation gate.
        try:text=path.read_text(encoding='utf-8')
        except UnicodeError:findings.append((str(rel),'unreadable text'));continue
        if path.suffix=='.py':
            try:ast.parse(text)
            except SyntaxError:findings.append((str(rel),'Python syntax'))
        for number,line in enumerate(text.splitlines(),1):
            if TOKEN.search(line):findings.append((str(rel)+':'+str(number),'credential shape'))
            if INTERNAL.search(line):findings.append((str(rel)+':'+str(number),'internal source path'))
            if '@' in line:
                for match in EMAIL.finditer(line):
                    addr=match.group().lower()
                    if addr not in ALLOWED_EMAILS and not addr.endswith(('@example.com','@example.org','@example.net')):
                        findings.append((str(rel)+':'+str(number),'non-demo contact'))
    return count,findings

if __name__=='__main__':
    count,findings=inspect()
    for filename,category in findings:print(filename,category)
    print('Checked',count,'release candidate files;',len(findings),'blocking findings. Heuristic check; not a complete security audit.')
    sys.exit(bool(findings))
