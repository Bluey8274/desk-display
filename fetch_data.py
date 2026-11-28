import json, os, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20).read()

def yahoo(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(sym) + "?range=5d&interval=1d"
    res = json.loads(get(url))["chart"]["result"][0]
    m = res["meta"]
    price = m["regularMarketPrice"]
    bars = [(t, c) for t, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]) if c is not None]
    off = m.get("gmtoffset", 0)
    day = lambda t: (t + off) // 86400
    prev = bars[-1][1] if day(bars[-1][0]) < day(m["regularMarketTime"]) else bars[-2][1]
    return {"v": price, "c": (price - prev) / prev * 100}

def gecko(coin):
    u = "https://api.coingecko.com/api/v3/simple/price?ids=%s&vs_currencies=aud&include_24hr_change=true" % coin
    d = json.loads(get(u))[coin]
    return {"v": d["aud"], "c": d["aud_24h_change"]}

def frankfurter():
    d = json.loads(get("https://api.frankfurter.dev/v1/latest?base=AUD&symbols=USD"))
    return {"v": d["rates"]["USD"], "c": None}

def news():
    for feed in ("10719986", "51120"):
        try:
            root = ET.fromstring(get("https://www.abc.net.au/news/feed/%s/rss.xml" % feed))
            t = [i.findtext("title") for i in root.iter("item") if i.findtext("title")]
            if t:
                return t[:8]
        except Exception as e:
            print("news feed", feed, "failed:", e)
    raise RuntimeError("no news")

old = {}
if os.path.exists("data.json"):
    try:
        old = json.load(open("data.json"))
    except Exception:
        pass
out = {"m": old.get("m", {}), "news": old.get("news", [])}

def attempt(name, *fns):
    for fn in fns:
        try:
            return fn()
        except Exception as e:
            print(name, "failed:", e)import json, os, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20).read()

def yahoo(sym):
    q = urllib.parse.quote(sym) + "?range=5d&interval=1d"
    try:
        raw = get("https://query1.finance.yahoo.com/v8/finance/chart/" + q)
    except Exception:
        raw = get("https://query2.finance.yahoo.com/v8/finance/chart/" + q)
    res = json.loads(raw)["chart"]["result"][0]
    m = res["meta"]
    price = m["regularMarketPrice"]
    bars = [(t, c) for t, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]) if c is not None]
    off = m.get("gmtoffset", 0)
    day = lambda t: (t + off) // 86400
    prev = bars[-1][1] if day(bars[-1][0]) < day(m["regularMarketTime"]) else bars[-2][1]
    return {"v": price, "c": (price - prev) / prev * 100}

def gecko(coin):
    u = "https://api.coingecko.com/api/v3/simple/price?ids=%s&vs_currencies=aud&include_24hr_change=true" % coin
    d = json.loads(get(u))[coin]
    return {"v": d["aud"], "c": d["aud_24h_change"]}

def frankfurter():
    d = json.loads(get("https://api.frankfurter.dev/v1/latest?base=AUD&symbols=USD"))
    return {"v": d["rates"]["USD"], "c": None}

def news():
    for feed in ("10719986", "51120"):
        try:
            root = ET.fromstring(get("https://www.abc.net.au/news/feed/%s/rss.xml" % feed))
            t = [i.findtext("title") for i in root.iter("item") if i.findtext("title")]
            if t:
                return t[:8]
        except Exception as e:
            print("news feed", feed, "failed:", e)
    raise RuntimeError("no news")

old = {}
if os.path.exists("data.json"):
    try:
        old = json.load(open("data.json"))
    except Exception:
        pass
out = {"m": old.get("m", {}), "news": old.get("news", [])}

def attempt(name, *fns):
    for fn in fns:
        try:
            return fn()
        except Exception as e:
            print(name, "failed:", e)
    return None

def put(key, val):
    if val:
        out["m"][key] = val

aud = attempt("audusd", lambda: yahoo("AUDUSD=X"), frankfurter)
put("audusd", aud)
put("asx", attempt("asx", lambda: yahoo("^AXJO")))
rate = aud["v"] if aud else (old.get("m", {}).get("audusd") or {}).get("v")
def goldapi(code):
    return {"v": json.loads(get("https://api.gold-api.com/price/" + code))["price"], "c": None}

for key, sym, code in (("gold", "GC=F", "XAU"), ("silver", "SI=F", "XAG")):
    r = attempt(key, lambda: yahoo(sym), lambda: goldapi(code))
    if r and rate:
        r["v"] = r["v"] / rate  # USD per oz -> AUD per oz
        put(key, r)
put("btc", attempt("btc", lambda: yahoo("BTC-AUD"), lambda: gecko("bitcoin")))
put("eth", attempt("eth", lambda: yahoo("ETH-AUD"), lambda: gecko("ethereum")))
n = attempt("news", news)
if n:
    out["news"] = n
out["updated"] = datetime.now(timezone.utc).isoformat()
json.dump(out, open("data.json", "w"), indent=1)
print(json.dumps(out)[:400])

    return None

def put(key, val):
    if val:
        out["m"][key] = val

aud = attempt("audusd", lambda: yahoo("AUDUSD=X"), frankfurter)
put("audusd", aud)
put("asx", attempt("asx", lambda: yahoo("^AXJO")))
rate = aud["v"] if aud else (old.get("m", {}).get("audusd") or {}).get("v")
for key, sym in (("gold", "GC=F"), ("silver", "SI=F")):
    r = attempt(key, lambda: yahoo(sym))
    if r and rate:
        r["v"] = r["v"] / rate  # USD per oz -> AUD per oz
        put(key, r)
put("btc", attempt("btc", lambda: yahoo("BTC-AUD"), lambda: gecko("bitcoin")))
put("eth", attempt("eth", lambda: yahoo("ETH-AUD"), lambda: gecko("ethereum")))
n = attempt("news", news)
if n:
    out["news"] = n
out["updated"] = datetime.now(timezone.utc).isoformat()
json.dump(out, open("data.json", "w"), indent=1)
print(json.dumps(out)[:400])
