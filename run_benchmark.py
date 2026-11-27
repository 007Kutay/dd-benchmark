#!/usr/bin/env python3
"""
Diferansiyel Denklemler Benchmark - model koşucu

Her soruyu her modele AYNI prompt ve AYNI ayarla, bağımsız bir istek olarak (yeni sohbet) gönderir.
Ham çıktıları ham_ciktilar.jsonl dosyasına ekler. Yarıda kalırsa tekrar çalıştır: biten (model, soru)
çiftlerini atlar.

OpenAI uyumlu her API ile çalışır:
  - OpenRouter (varsayılan):   export OPENROUTER_API_KEY=sk-or-...
  - Ollama (yerel, Task 6):    --base-url http://localhost:11434/v1 --api-key ollama
  - Google AI Studio (Gemini): --base-url https://generativelanguage.googleapis.com/v1beta/openai --api-key $GEMINI_API_KEY

Örnekler:
  python run_benchmark.py --models models.txt
  python run_benchmark.py --models models.txt --limit 5            # önce 5 soruyla dene
  python run_benchmark.py --model qwen2.5:7b --base-url http://localhost:11434/v1 --api-key ollama --sample30
"""
import argparse, csv, json, os, sys, time, datetime, random, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib.request, urllib.error

PROMPT = """Aşağıdaki diferansiyel denklem sorusunu çöz. Çözüm adımlarını yazabilirsin, ancak son satırda yalnızca sayısal sonucu şu biçimde ver:
CEVAP: <sayı>
Sayıyı 4 ondalık basamağa yuvarla, ondalık ayırıcı olarak nokta kullan (ör. CEVAP: -0.3679).

Soru: {soru}"""

lock = threading.Lock()

def load_questions(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def done_pairs(out):
    s = set()
    if os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    if r.get("hata") is None:
                        s.add((r["model"], r["soru_id"]))
                except Exception:
                    pass
    return s

def call(base_url, api_key, model, prompt, temperature, max_tokens, timeout):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature, "max_tokens": max_tokens}
    if "openrouter.ai" in base_url:
        body["usage"] = {"include": True}          # OpenRouter gerçek maliyeti döndürür
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}",
                                          "User-Agent": "dd-benchmark/1.0"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode())
    dt = time.time() - t0
    msg = data["choices"][0]["message"]
    usage = data.get("usage", {}) or {}
    return {"cikti": msg.get("content") or "", "sure_sn": round(dt, 2),
            "prompt_token": usage.get("prompt_tokens"), "cevap_token": usage.get("completion_tokens"),
            "maliyet_usd": usage.get("cost"), "model_surumu": data.get("model", model)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sorular", default="sorular.csv")
    ap.add_argument("--models", help="her satırda bir model kimliği (# ile başlayan satırlar atlanır)")
    ap.add_argument("--model", action="append", help="tek model (birden çok kez verilebilir)")
    ap.add_argument("--base-url", default="https://openrouter.ai/api/v1")
    ap.add_argument("--api-key", default=os.environ.get("OPENROUTER_API_KEY"))
    ap.add_argument("--out", default="ham_ciktilar.jsonl")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-tokens", type=int, default=8000)
    ap.add_argument("--workers", type=int, default=4, help="paralel istek sayısı (rate limit yerse düşür)")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--limit", type=int, help="yalnızca ilk N soru (deneme için)")
    ap.add_argument("--ids", help="virgülle soru id'leri, ör. IN-001,AI-010")
    ap.add_argument("--sample30", action="store_true", help="Task 6: 3 kategori x 3 zorluk karışık sabit 30 soru")
    ap.add_argument("--not", dest="note", default="", help="sonuclar.csv not sütununa yazılacak erişim yolu, ör. 'OpenRouter'")
    a = ap.parse_args()

    models = list(a.model or [])
    if a.models:
        models += [l.strip() for l in open(a.models, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not models: sys.exit("Model ver: --models models.txt veya --model <id>")
    if not a.api_key: sys.exit("API anahtarı yok: export OPENROUTER_API_KEY=... ya da --api-key")

    Q = load_questions(a.sorular)
    if a.ids:
        keep = set(a.ids.split(",")); Q = [q for q in Q if q["id"] in keep]
    if a.sample30:
        rnd = random.Random(42); by = {}
        for q in Q: by.setdefault((q["alt_kategori"], q["zorluk"]), []).append(q)
        Q = []
        for k in sorted(by): Q += rnd.sample(by[k], min(5, len(by[k])))
        Q = Q[:30]
    if a.limit: Q = Q[:a.limit]

    done = done_pairs(a.out)
    # soru soru sırayla, modeller arasında dönüşümlü: yük tüm modellere yayılır, tek modelin dakika sınırı dolmaz
    jobs = [(m, q) for q in Q for m in models if (m, q["id"]) not in done]
    print(f"{len(models)} model x {len(Q)} soru; yapılacak {len(jobs)} istek (biten {len(done)} atlandı)")
    note = a.note or ("OpenRouter" if "openrouter" in a.base_url else a.base_url)

    def work(m, q):
        err = ""
        for attempt in range(6):
            try:
                r = call(a.base_url, a.api_key, m, PROMPT.format(soru=q["soru"]), a.temperature, a.max_tokens, a.timeout)
                r.update(hata=None); return r
            except urllib.error.HTTPError as e:
                err = f"HTTP {e.code}: {e.read().decode()[:200]}"
                if e.code in (429, 500, 502, 503, 504): time.sleep(min(60, 5 * 2**attempt)); continue
                return {"hata": err}
            except Exception as e:
                err = repr(e); time.sleep(min(60, 3 * 2**attempt))
        return {"hata": err}

    n = 0
    with ThreadPoolExecutor(a.workers) as ex, open(a.out, "a", encoding="utf-8") as f:
        futs = {ex.submit(work, m, q): (m, q) for m, q in jobs}
        for fu in as_completed(futs):
            m, q = futs[fu]; r = fu.result()
            rec = {"soru_id": q["id"], "model": m, "tarih": datetime.datetime.now().isoformat(timespec="seconds"),
                   "temperature": a.temperature, "max_tokens": a.max_tokens, "erisim": note, **r}
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
            n += 1
            print(f"[{n}/{len(jobs)}] {m} {q['id']} " + ("HATA " + r["hata"][:80] if r.get("hata") else f"{r['sure_sn']}s"))
    print("Bitti ->", a.out, "| Şimdi: python score.py")

if __name__ == "__main__":
    main()
