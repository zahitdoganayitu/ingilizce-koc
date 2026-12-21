// Safari motoru (WebKit) ile aynı senaryolar — Xcode/simülatör gerekmez, pencere açmaz, ses çıkarmaz.
// iPhone değildir: dokunma, klavye ve ana ekran davranışını kanıtlamaz; yalnız motor uyumunu sınar.
// Kullanım: python3 araclar/webkit.py URL
import WebKit
let a = CommandLine.arguments
let sen = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: a[2]))) as! [String: Any]
let liste = sen["liste"] as! [[String]]
@MainActor class K: NSObject, WKNavigationDelegate {
  var bitti: CheckedContinuation<Void, Never>?
  func webView(_ w: WKWebView, didFinish n: WKNavigation!) { bitti?.resume(); bitti = nil }
  func webView(_ w: WKWebView, didFail n: WKNavigation!, withError e: Error) { bitti?.resume(); bitti = nil }
  func git(_ w: WKWebView, _ u: String) async { await withCheckedContinuation { c in bitti = c; w.load(URLRequest(url: URL(string: u)!)) } }
}
Task { @MainActor in
  let c = WKWebViewConfiguration(); c.websiteDataStore = .nonPersistent()
  c.userContentController.addUserScript(WKUserScript(source: sen["sahte"] as! String, injectionTime: .atDocumentStart, forMainFrameOnly: false))
  let w = WKWebView(frame: NSRect(x: 0, y: 0, width: 390, height: 844), configuration: c); let k = K(); w.navigationDelegate = k
  var ok = 0
  for s in liste {
    await k.git(w, a[1]); _ = try? await w.callAsyncJavaScript(s[1], contentWorld: .page)
    await k.git(w, a[1] + "?v=\(ok)"); try? await Task.sleep(nanoseconds: 150_000_000)
    var r = "yanıt yok"
    do { r = (try await w.callAsyncJavaScript(s[2], contentWorld: .page)) as? String ?? r } catch { r = "❌ EXC " + ((error as NSError).userInfo["WKJavaScriptExceptionMessage"] as? String ?? "\(error)") }
    if r.hasPrefix("✅") { ok += 1 } else { print(r.prefix(260), "·", s[0]) }
  }
  print("\(ok)/\(liste.count) geçti (WebKit)"); exit(ok == liste.count ? 0 : 1)
}
RunLoop.main.run()
