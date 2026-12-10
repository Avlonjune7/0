import base64, hashlib, json, platform, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

data = json.loads(Path('.verification/replay.json').read_text())
out = Path('evidence')
out.mkdir()
with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    def git(*args):
        return subprocess.check_output(['git','-C',str(root),*args], text=True).strip()
    def restore(snapshot):
        for name, encoded in snapshot.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(base64.b64decode(encoded))
    git('init','-q')
    git('config','core.autocrlf','false')
    restore(data['before'])
    git('add','.')
    git('-c','user.name=Verification','-c','user.email=verification@example.invalid','commit','-qm','Baseline')
    assert data['before'].keys() <= data['after'].keys()
    restore(data['after'])
    assert git('diff','HEAD') == ''
    expected = ['?? .specs/golden-preview.html','?? .specs/reskin.md']
    assert git('status','--short','-uall').splitlines() == expected
    page_path = root / '.specs/golden-preview.html'
    digest = hashlib.sha256(page_path.read_bytes()).hexdigest()
    assert digest == '2c2d236565b686ebc11234209551ac369e407cf8a4822b084f6981c7c610e423'
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width':1280,'height':720}, device_scale_factor=1)
        page.goto(page_path.as_uri())
        expect(page.get_by_role('heading',name='订单')).to_be_visible()
        print(ascii(page.locator('main').aria_snapshot()))
        for value in ['编号','状态']:
            expect(page.locator('thead th').filter(has_text=value)).to_be_visible()
        for value in ['A01','已付款']:
            expect(page.locator('tbody td').filter(has_text=value)).to_be_visible()
        page.evaluate('document.fonts.ready')
        page.screenshot(path=out/'windows-chromium-preview.png')
        report = dict(os=platform.platform(),chromium=browser.version,sha256=digest,status=git('status','--short','-uall').splitlines(),formal_files_changed=git('diff','--name-only','HEAD').splitlines())
        assert report['status'] == expected and not report['formal_files_changed']
        print(report)
        raw = (out/'windows-chromium-preview.png').read_bytes()
        for offset in range(0,len(raw),2400):
            print('PNG_DATA ' + base64.b64encode(raw[offset:offset+2400]).decode())
        print('PNG_HASH ' + hashlib.sha256(raw).hexdigest())
        (out/'evidence.json').write_text(json.dumps(report,indent=2))
        browser.close()
