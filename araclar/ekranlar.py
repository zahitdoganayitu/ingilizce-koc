"""Ekran ekran gezer: PNG + ölçüm (yatay taşma, kesilen metin, 44px altı dokunma hedefi, 16px altı giriş alanı, düşük kontrast).
Kullanım: CDP_PORT=9361 python3 araclar/ekranlar.py URL ÇIKTI_DİZİNİ [telefon|masaustu]"""
import base64, os, sys
A = sys.argv[1:]; sys.argv = ['x', 'yok']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'senaryo.py'), encoding='utf-8').read().split("if __name__ == '__main__':")[0].replace('sys.argv, ARG', 'sys.argv, ARG', 1))
url, out, kip = A[0], A[1], (A[2] if len(A) > 2 else 'telefon')
W, H, MOB = {'telefon': (375, 667, True), 'masaustu': (1280, 800, False)}[kip]
os.makedirs(out, exist_ok=True)
OLC = r'''(()=>{const V=document.querySelector('.view.active'),app=[...V.querySelectorAll('*'),...document.querySelectorAll('header *,nav *')];const r=[];
const vis=e=>{const b=e.getBoundingClientRect();return b.width>0&&b.height>0&&getComputedStyle(e).visibility!=='hidden';};
const ad=e=>(e.className&&String(e.className).slice(0,22)||e.tagName)+' "'+(e.textContent||e.placeholder||'').trim().slice(0,24)+'"';
const m=document.querySelector('main');if(m.scrollWidth>m.clientWidth+1)r.push('YATAY TAŞMA '+(m.scrollWidth-m.clientWidth));
const P=c=>{const k=c.match(/[\d.]+/g).map(Number);return k.length<4?[...k,1]:k;},L=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4;});return .2126*f[0]+.7152*f[1]+.0722*f[2];};
const bg=e=>{for(let x=e;x;x=x.parentElement){const s=getComputedStyle(x);if(s.backgroundImage!=='none'&&!x.matches('.app')){const g=s.backgroundImage.match(/rgba?\([^)]+\)/);if(g&&P(g[0])[3]>.9)return P(g[0]);}const c=P(s.backgroundColor);if(c[3]>.9)return c;}return [22,24,47,1];};
const G=new Set();for(const e of app){if(!vis(e))continue;const b=e.getBoundingClientRect(),s=getComputedStyle(e);
 if((e.tagName==='BUTTON'||e.tagName==='SELECT')&&(b.height<43.5||b.width<43.5))G.add('KÜÇÜK '+Math.round(b.width)+'x'+Math.round(b.height)+' '+ad(e));
 if(/INPUT|TEXTAREA|SELECT/.test(e.tagName)&&parseFloat(s.fontSize)<16)G.add('iOS ZOOM '+s.fontSize+' '+ad(e));
 if(e.scrollWidth>e.clientWidth+1&&e.clientWidth&&s.overflowX!=='visible'&&!e.matches('main'))G.add('KESİK '+ad(e));
 if(b.right>innerWidth+1||b.left<-1)G.add('EKRAN DIŞI '+ad(e));
 if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&/[a-zA-ZğüşöçıİĞÜŞÖÇ]/.test(e.textContent)&&!e.disabled){const c=P(s.color),k=bg(e),mix=c.slice(0,3).map((v,i)=>v*c[3]+k[i]*(1-c[3]));const a=L(mix),z=L(k),o=(Math.max(a,z)+.05)/(Math.min(a,z)+.05),f=parseFloat(s.fontSize);if(o<(f>=24||f>=18.6&&+s.fontWeight>=700?3:4.5))G.add('KONTRAST '+o.toFixed(1)+' '+f+'px '+ad(e));if(f<11)G.add('YAZI '+f+'px '+ad(e));}
}
return r.concat([...G]).slice(0,40);})()'''
once = "localStorage.setItem('ing:srs:states',JSON.stringify(SEED(%d,%d)));localStorage.setItem('ing:srs:stats',JSON.stringify({dailyGoal:6,streak:4,lastStudy:gun(0),newDate:gun(0),newToday:%d,freezes:1}));"
EK = [
 ('01-ogren-yeni', '', "0"), ('02-ogren-cevap', '', "$('#revealBtn').click()"),
 ('03-tersine', once % (4, 3, 6), "document.querySelector('.btn.reveal').click()"), ('04-dinle', once % (4, 2, 6), "0"),
 ('05-dikte', once % (4, 4, 6), "0"), ('06-yaz-yanlis', once % (4, 5, 6), "$('.type-in').value='hav';$('.btn.reveal').click()"),
 ('07-karsilama', once % (60, 2, 0), "0"), ('08-bitti', once % (0, 2, 6), "0"),
 ('10-diz', '', "switchTab('sentence')"), ('11-cevir', '', "switchTab('sentence');$('#sentSeg [data-m=translate]').click();$('#trInput').value='I am go to work yesterday';$('#trCheck').click()"),
 ('20-hazirlik', '', "switchTab('interview')"), ('21-kit', '', "switchTab('interview');const q=$('#intPrep .qa');q.querySelector('button').click();q.querySelector('.kit-open').click()"),
 ('22-kulak', '', "switchTab('interview');$('#intSeg [data-m=ear]').click()"), ('23-cift', '', "switchTab('interview');$('#intSeg [data-m=ear]').click();$('[data-e=p]').click()"),
 ('24-akicilik', '', "switchTab('interview');$('#intSeg [data-m=drill]').click()"), ('25-prova', '', "switchTab('interview');$('#intSeg [data-m=mock]').click();$('#chatInput').value='I am student and I work in team';sendMock()"),
 ('30-oku', '', "switchTab('ai');genReading()"), ('31-yaz', '', "switchTab('ai');$('#aiSeg [data-m=write]').click();$('#writeInput').value='She go to school. I am agree with you.';$('#checkWriteBtn').click()"), ('32-kaliplar', '', "switchTab('ai');$('#aiSeg [data-m=chunks]').click();$('#chunksArea .shadow-btn').click()"),
 ('40-ilerleme', once % (90, 4, 3), "switchTab('progress')"), ('41-rehber', '', "switchTab('progress');document.querySelector('#guideArea .acc button').click();document.querySelector('main').scrollTop=9999"),
]
br = WS(json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/version'))['webSocketDebuggerUrl'])
ctx = br.call('Target.createBrowserContext')['result']['browserContextId']
tid = br.call('Target.createTarget', url='about:blank', browserContextId=ctx)['result']['targetId']
ws = WS(f'ws://127.0.0.1:{PORT}/devtools/page/{tid}')
def js(e):
    r = ws.call('Runtime.evaluate', expression=e, awaitPromise=True, returnByValue=True).get('result', {})
    return 'EXC ' + str(r['exceptionDetails'].get('exception', {}).get('description'))[:200] if 'exceptionDetails' in r else r.get('result', {}).get('value')
def nav(u):
    ws.call('Page.navigate', url=u)
    for _ in range(100):
        time.sleep(.05)
        if js('document.readyState') == 'complete': break
ws.call('Page.enable'); ws.call('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=2 if MOB else 1, mobile=MOB)
ws.call('Page.addScriptToEvaluateOnNewDocument', source=SAHTE)
top = {}
for ad, o, git in EK:
    nav(url); js('localStorage.clear()'); js('(()=>{const SEED=%s;%s})()' % (SEED, o)); nav(url + '?e=' + ad)
    e = js('(async()=>{%s;await wait(700);if(document.activeElement)document.activeElement.blur();})()' % git)
    if e: print(ad, e)
    open(f'{out}/{ad}.png', 'wb').write(base64.b64decode(ws.call('Page.captureScreenshot', format='png')['result']['data']))
    for x in js(OLC) or []: top.setdefault(x, []).append(ad)
for x, y in sorted(top.items()): print(x, '·', ' '.join(y)[:70])
br.call('Target.disposeBrowserContext', browserContextId=ctx)
