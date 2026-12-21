"""Davranış senaryoları — gerçek (headless) Chrome'da, SESSİZ. Her senaryo temiz localStorage ile açılır.
Kullanım: CDP_PORT=9361 python3 araclar/senaryo.py http://127.0.0.1:8791/ing/index.html [ad-filtresi]
Sahteler: speechSynthesis (kayıt tutar; cancel iOS Safari gibi onend tetikler), SpeechRecognition (__rec), saat (__off ms).
JS gövdesi `return {ok:bool, not:"kanıt"}` döndürür. Yeni hata = önce kalan senaryo, sonra düzeltme."""
import json, os, sys, time, urllib.request
sys.argv, ARG = [sys.argv[0], 'yok'], sys.argv[1:]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cdp.py'), encoding='utf-8').read().split("cmd = sys.argv[1]")[0]
exec(src)

SAHTE = r'''
(()=>{ if(window.top!==window)return;
const RD=Date, off=()=>+(sessionStorage.getItem('__off')||0);
window.Date=class extends RD{constructor(...a){a.length?super(...a):super(RD.now()+off());}static now(){return RD.now()+off();}};
window.__sp=[];let cur=null;
const S=window.speechSynthesis;
if(sessionStorage.getItem('__nosp')){delete window.speechSynthesis;Object.defineProperty(window,'speechSynthesis',{value:undefined,configurable:true});delete Window.prototype.speechSynthesis;delete window.speechSynthesis;}
else if(S){S.speak=u=>{__sp.push(u.text);cur=u;u.__t=setTimeout(()=>{if(cur===u){cur=null;u.onend&&u.onend({});}},window.__spMs||400);};
S.cancel=()=>{const u=cur;cur=null;if(u){clearTimeout(u.__t);setTimeout(()=>u.onend&&u.onend({}),0);}};}
window.__rec=null;
class R{start(){window.__rec=this;}stop(){setTimeout(()=>this.onend&&this.onend({}),30);}}
if(!sessionStorage.getItem('__norec')){window.SpeechRecognition=R;window.webkitSpeechRecognition=R;}
window.__err=[];addEventListener('error',e=>__err.push(e.message));addEventListener('unhandledrejection',e=>__err.push(String(e.reason)));
window.confirm=()=>true;
window.wait=ms=>new Promise(r=>setTimeout(r,ms));
window.gun=n=>{const d=new Date(Date.now()+n*864e5);return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate();};
window.gb=n=>new Date().setHours(0,0,0,0)+n*864e5;
})()'''

# Tohum: n kelime görülmüş, hepsi bugün tekrarda
SEED = r'''(n,box=2,lvl=0)=>{const st={};WORDS.slice(0,n).forEach(w=>st[w.id]={seen:true,box,interval:3,nextReview:gb(-1)});return st;}'''

SEN = []
def s(ad, js, once='', ls=None, ss=None): SEN.append((ad, js, once, ls or {}, ss or {}))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'senaryolar.py'), encoding='utf-8').read())

if __name__ == '__main__':
    url = ARG[0]; ek = ARG[1] if len(ARG) > 1 else ''
    # "2/3" = üçte birlik 2. parça (paralel koşu); başka metin = ad filtresi
    pi, pn = map(int, ek.split('/')) if '/' in ek and ek.replace('/', '').isdigit() else (1, 1)
    flt = '' if pn > 1 else ek
    # her süreç kendi tarayıcı bağlamında: localStorage paylaşılmaz, parçalar birbirini bozmaz
    br = WS(json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/version'))['webSocketDebuggerUrl'])
    ctx = br.call('Target.createBrowserContext')['result']['browserContextId']
    tid = br.call('Target.createTarget', url='about:blank', browserContextId=ctx, newWindow=True)['result']['targetId']
    ws = WS(f'ws://127.0.0.1:{PORT}/devtools/page/{tid}')
    def js(e):
        r = ws.call('Runtime.evaluate', expression=e, awaitPromise=True, returnByValue=True).get('result', {})
        if 'exceptionDetails' in r: return {'ok': False, 'not': 'EXC ' + json.dumps(r['exceptionDetails'].get('exception', {}).get('description', ''))[:300]}
        return r.get('result', {}).get('value')
    def nav(u):
        ws.call('Page.navigate', url=u)
        for _ in range(100):
            time.sleep(.05)
            if js('document.readyState') == 'complete': break
        time.sleep(.15)
    ws.call('Emulation.setFocusEmulationEnabled', enabled=True)  # paralel koşuda arka sekme sayılıp smooth kaydırma durmasın
    ws.call('Page.enable'); ws.call('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=1, mobile=True)
    ws.call('Page.addScriptToEvaluateOnNewDocument', source=SAHTE)
    kal = 0; say = 0
    for i, (ad, gov, once, ls, ss) in enumerate(SEN):
        if (flt and flt not in ad) or i % pn != pi - 1: continue
        say += 1
        nav(url)
        js('localStorage.clear();sessionStorage.clear()')
        js('(()=>{%s;const L=%s,Q=%s;for(const k in L)localStorage.setItem(k,L[k]);for(const k in Q)sessionStorage.setItem(k,Q[k]);const SEED=%s;%s})()' % ('', json.dumps(ls), json.dumps(ss), SEED, once))
        nav(url + '?v=%d' % time.time())
        r = js('(async()=>{const SEED=%s;%s})()' % (SEED, gov)) or {'ok': False, 'not': 'dönüş yok'}
        kal += not r.get('ok')
        print(('✅ ' if r.get('ok') else '❌ ') + ad + '  · ' + str(r.get('not', '')))
    print(f'{say-kal}/{say} geçti')
    br.call('Target.disposeBrowserContext', browserContextId=ctx)
    sys.exit(1 if kal else 0)
