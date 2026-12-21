"""Service worker testi: kendi sunucusunu açar; normal / kapalı / 503 / çok yavaş durumda sayfa açılıyor mu.
Kullanım: CDP_PORT=9361 python3 araclar/cevrimdisi.py KLASÖR"""
import http.server, os, socketserver, sys, threading
A = sys.argv[1:]; sys.argv = ['x', 'yok']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'senaryo.py'), encoding='utf-8').read().split("if __name__ == '__main__':")[0])
KIP = ['normal']
class Sunucu(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=A[0], **k)
    def log_message(self, *a): pass
    def do_GET(self):
        if KIP[0] == 'kapali': self.close_connection = True; self.connection.close(); return
        if KIP[0] == '503': self.send_error(503); return
        if KIP[0] == 'yavas': time.sleep(9)
        try: super().do_GET()
        except (BrokenPipeError, ValueError): pass
class TS(socketserver.ThreadingTCPServer): allow_reuse_address = daemon_threads = True
srv = TS(('127.0.0.1', 0), Sunucu); url = f'http://127.0.0.1:{srv.server_address[1]}/'
threading.Thread(target=srv.serve_forever, daemon=True).start()
srv.handle_error = lambda *a: None
br = WS(json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/version'))['webSocketDebuggerUrl'])
ctx = br.call('Target.createBrowserContext')['result']['browserContextId']
tid = br.call('Target.createTarget', url='about:blank', browserContextId=ctx)['result']['targetId']
ws = WS(f'ws://127.0.0.1:{PORT}/devtools/page/{tid}')
def js(e): return ws.call('Runtime.evaluate', expression=e, awaitPromise=True, returnByValue=True).get('result', {}).get('result', {}).get('value')
ws.call('Page.enable'); ws.call('Network.enable'); ws.call('Network.setCacheDisabled', cacheDisabled=False)
ws.call('Page.addScriptToEvaluateOnNewDocument', source=SAHTE)
ws.call('Page.navigate', url=url); time.sleep(2)
js("navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready).then(()=>new Promise(r=>setTimeout(r,800)))")
kal = 0
for kip in ['normal', 'kapali', '503', 'yavas']:
    KIP[0] = kip; t = time.time()
    ws.call('Page.navigate', url=url + 'index.html?x=' + kip)
    ok = False
    while time.time() - t < 7 and not ok:
        time.sleep(.2); ok = js("location.search==='?x=%s'&&!!document.querySelector('#studyArea .card')" % kip) is True
    kal += not ok
    print(('✅' if ok else '❌'), kip, f'· {"açıldı" if ok else "AÇILMADI"} {time.time()-t:.1f} sn')
br.call('Target.disposeBrowserContext', browserContextId=ctx)
sys.exit(1 if kal else 0)
