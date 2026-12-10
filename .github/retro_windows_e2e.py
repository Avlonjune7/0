import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

assert os.name == 'nt'
root = Path(r'D:\project\示例 app')
other = root.with_name(root.name + '-old')
sub = root / 'src'
sub.mkdir(parents=True)
other.mkdir()
home = Path.home()
print(platform.platform(), 'Python', platform.python_version(), 'project', root)
codex = home / '.codex'
gemini = home / '.gemini'
installed = Path(os.environ['RUNNER_TEMP']) / 'installed-skills'
installed.mkdir()
subprocess.run([sys.executable, '-B', 'scripts/deploy.py', '--target', str(installed)], check=True)
script = installed / '0-retro/scripts/project_sessions.py'
expected = {}
foreign = []
roles = ['user', 'assistant']
def log(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(('\r\n'.join(json.dumps(r, ensure_ascii=False) for r in rows)+'\r\n').encode('utf-8-sig'))

def add(client, cwd, texts, *, archived=False, indexed=False, target=True):
    sid = str(uuid4())
    if target:
        expected[(client, sid)] = list(zip(roles, texts))
    else:
        foreign.append(sid)
    if client == 'codex':
        base = codex / ('archived_sessions' if archived else 'sessions/2026/12/11')
        rows = [{'type':'session_meta','payload':{'id':sid,'cwd':str(cwd)}}]
        for i,(role,text) in enumerate(zip(roles,texts)):
            rows.append({'type':'response_item','timestamp':f'2026-12-11T00:00:0{i}Z','payload':{'type':'message','role':role,'content':[{'type':'input_text' if i==0 else 'output_text','text':text}]}})
        log(base / f'rollout-2026-12-11-{sid}.jsonl', rows)
    else:
        app = gemini / ('antigravity-cli' if indexed else 'antigravity-ide')
        folder = app / 'brain' / sid / '.system_generated/logs'
        if indexed:
            cache = app / 'cache/last_conversations.json'
            cache.parent.mkdir(exist_ok=True, parents=True)
            index = json.loads(cache.read_text()) if cache.exists() else {}
            index[str(cwd)] = sid
            cache.write_text(json.dumps(index))
        rows = [{'type':'USER_INPUT','created_at':'2026-12-11T00:00:00Z','content':'<USER_REQUEST>'+texts[0]+'</USER_REQUEST>'},
                {'type':'PLANNER_RESPONSE','created_at':'2026-12-11T00:00:01Z','content':texts[1]}]
        if not indexed:
            rows[0]['workspacePaths'] = [str(cwd)]
        log(folder / 'transcript_full.jsonl', rows)
        log(folder / 'transcript.jsonl', [dict(rows[0],content='TRUNCATED')])

add('codex', str(root).upper(), ['首条：测试中文🚀','尾条\n第二行'])
add('codex', sub, ['归档开头','归档结束'], archived=True)
add('antigravity', sub, ['CLI 开头','CLI 尾条'], indexed=True)
add('antigravity', root, ['IDE 开头','IDE 尾条'])
add('codex', other, ['外部项目提到 '+str(root),'FOREIGN'], target=False)
add('antigravity', other, ['邻居项目','FOREIGN'], indexed=True, target=False)
def collect(path):
    raw = subprocess.check_output([sys.executable,'-B',str(script),str(path)])
    report = json.loads(raw.decode('utf-8'))
    return report,{(s['client'],s['id']):[(m['role'],m['text']) for m in s['messages']] for s in report['sessions']}
report, got = collect(root)
assert got == expected, (got, expected)
assert report['found'] == report['with_text'] == 4 and not report['issues'],report
reverse, neighbors = collect(other)
assert {k[1] for k in neighbors} == set(foreign) and reverse['found'] == 2 and not reverse['issues'],reverse
print('PASS target IDs=4/4, messages=8/8, foreign IDs=0/2; reverse lookup=2/2')
print('DEFAULT ROOTS:', report['scanned_roots'])
