"""senaryolar.py'yi Safari motorunda (WebKit) koşar. Kullanım: python3 araclar/webkit.py URL [1/3]"""
import json, os, subprocess, sys, tempfile
A = sys.argv[1:]; sys.argv = ['x', 'yok']; D = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(D, 'senaryo.py')
exec(open(__file__, encoding='utf-8').read().split("if __name__ == '__main__':")[0])
i, n = map(int, (A[1] if len(A) > 1 else '1/1').split('/'))
L = [[ad, "localStorage.clear();sessionStorage.clear();const L=%s,Q=%s;for(const k in L)localStorage.setItem(k,L[k]);for(const k in Q)sessionStorage.setItem(k,Q[k]);const SEED=%s;%s" % (json.dumps(ls), json.dumps(ss), SEED, once),
      "const SEED=%s;const r=await (async()=>{%s})();return (r&&r.ok?'✅ ':'❌ ')+(r?r.not:'')" % (SEED, gov)] for ad, gov, once, ls, ss in SEN][i-1::n]
f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump({'sahte': SAHTE, 'liste': L}, f); f.close()
ex = os.path.join(tempfile.gettempdir(), 'ing-webkit')
src = os.path.join(D, 'webkit.swift')
if not os.path.exists(ex) or os.path.getmtime(ex) < os.path.getmtime(src): subprocess.run(['swiftc', '-O', '-o', ex, src], check=True)
sys.exit(subprocess.run([ex, A[0], f.name]).returncode)
