#!/usr/bin/env python3
"""
Puanlama + rapor: ham_ciktilar.jsonl + sorular.csv -> sonuclar.csv, ozet.md, grafikler/*.png

Puanlama ekrandan değil HAM ÇIKTIDAN, kodla yapılır:
  - Son 'CEVAP:' satırındaki sayı okunur (unicode eksi, virgüllü ondalık, a/b kesri desteklenir).
  - Doğru: |model − anahtar| <= 0.001 * max(1, |anahtar|)
  - CEVAP satırı yoksa veya sayı okunamıyorsa: yanlış (not = format_hatasi)
Kullanım:  python score.py   [--fiyat fiyatlar.csv]
"""
import argparse, csv, json, re, os, math
from collections import defaultdict

def parse_answer(text):
    if not text: return None
    hits = re.findall(r"CEVAP\s*[:：]\s*(.+)", text, flags=re.I)
    if not hits: return None
    s = hits[-1].strip()
    s = s.replace("−", "-").replace("–", "-").replace("$", "").replace("\\(", "").replace("\\)", "")
    s = re.sub(r"\\boxed\{([^}]*)\}", r"\1", s).replace("*", "").strip()
    m = re.match(r"^\s*(-?\d+)\s*/\s*(\d+)", s)                       # kesir
    if m and int(m.group(2)) != 0: return int(m.group(1)) / int(m.group(2))
    m = re.match(r"^\s*([-+]?\d+(?:[.,]\d+)?(?:[eE][-+]?\d+)?)(?![A-Za-zπ\d])", s)
    if not m: return None
    v = m.group(1)
    if "," in v and "." not in v: v = v.replace(",", ".")
    try: return float(v)
    except ValueError: return None

def correct(pred, key):
    return pred is not None and abs(pred - key) <= 1e-3 * max(1.0, abs(key))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sorular", default="sorular.csv")
    ap.add_argument("--ham", default=None, help="virgülle dosyalar; boşsa klasördeki tüm ham*.jsonl")
    ap.add_argument("--fiyat", help="isteğe bağlı: model,giris_usd_per_m,cikis_usd_per_m (API maliyet döndürmezse)")
    ap.add_argument("--outdir", default=".")
    a = ap.parse_args()

    Q = {q["id"]: q for q in csv.DictReader(open(a.sorular, encoding="utf-8-sig"))}
    prices = {}
    if a.fiyat:
        for r in csv.DictReader(open(a.fiyat, encoding="utf-8")):
            prices[r["model"]] = (float(r["giris_usd_per_m"]), float(r["cikis_usd_per_m"]))

    last = {}
    import glob
    files = a.ham.split(",") if a.ham else sorted(glob.glob("ham*.jsonl"))
    for line in (l for fn in files for l in open(fn, encoding="utf-8")):
        if not line.strip(): continue
        r = json.loads(line)
        if r.get("hata") is None: last[(r["model"], r["soru_id"])] = r       # aynı çift tekrar koşulduysa sonuncusu

    rows = []
    for (m, qid), r in sorted(last.items()):
        q = Q[qid]; key = float(q["dogru_cevap"]); pred = parse_answer(r.get("cikti", ""))
        cost = r.get("maliyet_usd")
        if cost is None and m in prices and r.get("prompt_token") is not None:
            pin, pout = prices[m]; cost = (r["prompt_token"] * pin + (r.get("cevap_token") or 0) * pout) / 1e6
        notes = [r.get("erisim", ""), f"surum={r.get('model_surumu', m)}", f"T={r.get('temperature')}", r.get("tarih", "")]
        if pred is None: notes.append("format_hatasi")
        rows.append(dict(soru_id=qid, model=m, cevap="" if pred is None else pred, dogru_mu=int(correct(pred, key)),
                         sure_sn=r.get("sure_sn"), tahmini_maliyet="" if cost is None else round(cost, 6),
                         cevap_token=r.get("cevap_token"), not_=" | ".join(x for x in notes if x),
                         kaynak=q["kaynak"], zorluk=int(q["zorluk"]), alt=q["alt_kategori"], kat=q["kategori"], tip=q["tip"]))

    os.makedirs(os.path.join(a.outdir, "grafikler"), exist_ok=True)
    with open(os.path.join(a.outdir, "sonuclar.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["soru_id", "model", "cevap", "dogru_mu", "sure_sn", "tahmini_maliyet", "not"])
        for r in rows: w.writerow([r["soru_id"], r["model"], r["cevap"], r["dogru_mu"], r["sure_sn"], r["tahmini_maliyet"], r["not_"]])

    # ---------- özet tablolar ----------
    models = sorted({r["model"] for r in rows})
    def acc(filt):
        out = {}
        for m in models:
            L = [r for r in rows if r["model"] == m and filt(r)]
            out[m] = (sum(r["dogru_mu"] for r in L) / len(L) * 100, len(L)) if L else (float("nan"), 0)
        return out
    cols = [("Genel", lambda r: True), ("İnsan", lambda r: r["kaynak"] == "insan"), ("AI", lambda r: r["kaynak"] == "ai"),
            ("Kolay", lambda r: r["zorluk"] == 1), ("Orta", lambda r: r["zorluk"] == 2), ("Zor", lambda r: r["zorluk"] == 3),
            ("1. mertebe yöntemler", lambda r: r["kat"] == "birinci_mertebe_yontemler"),
            ("Modelleme", lambda r: r["kat"] == "modelleme_ve_uygulama"),
            ("2.+ mertebe", lambda r: r["kat"] == "ikinci_ve_yuksek_mertebe")]
    table = {name: acc(f) for name, f in cols}
    order = sorted(models, key=lambda m: -table["Genel"][m][0])
    stats = {}
    for m in models:
        L = [r for r in rows if r["model"] == m]
        nc = sum(r["dogru_mu"] for r in L)
        costs = [r["tahmini_maliyet"] for r in L if r["tahmini_maliyet"] != ""]
        tot = sum(costs) if len(costs) == len(L) else None
        secs = [r["sure_sn"] for r in L if r["sure_sn"] is not None]
        toks = [r["cevap_token"] for r in L if r["cevap_token"]]
        stats[m] = dict(n=len(L), dogru=nc, maliyet=tot, per_correct=(tot / nc if (tot is not None and nc) else None),
                        sn=sum(secs) / len(secs) if secs else None, tok=sum(toks) / len(toks) if toks else None,
                        fmt=sum("format_hatasi" in r["not_"] for r in L))

    with open(os.path.join(a.outdir, "ozet.md"), "w", encoding="utf-8") as f:
        f.write("## Skor tablosu (% doğru)\n\n| Model | " + " | ".join(c for c, _ in cols) + " | Soru | Format hatası |\n")
        f.write("|---" * (len(cols) + 3) + "|\n")
        for m in order:
            f.write(f"| {m} | " + " | ".join(f"{table[c][m][0]:.1f}" for c, _ in cols) + f" | {stats[m]['n']} | {stats[m]['fmt']} |\n")
        eksik = [m for m in order if stats[m]['n'] < len(Q)]
        if eksik: f.write("\n> Eksik koşum: " + ", ".join(f"{m} ({stats[m]['n']}/{len(Q)})" for m in eksik) + "\n")
        f.write("\n## Maliyet ve süre\n\n| Model | Toplam maliyet ($) | Doğru cevap başına ($) | Ort. süre (sn/soru) | Ort. cevap token |\n|---|---|---|---|---|\n")
        for m in order:
            s = stats[m]
            fmt = lambda v, p: "—" if v is None else f"{v:.{p}f}"
            f.write(f"| {m} | {fmt(s['maliyet'], 4)} | {fmt(s['per_correct'], 5)} | {fmt(s['sn'], 1)} | {fmt(s['tok'], 0)} |\n")
        # İnsan vs AI: hangisi daha zor?
        both = [m for m in models if table['İnsan'][m][1] and table['AI'][m][1]]
        if both:
            hi = sum(table['İnsan'][m][0] for m in both) / len(both); ai = sum(table['AI'][m][0] for m in both) / len(both)
            f.write(f"\n## İnsan vs AI soruları\n\nOrtalama doğruluk ({len(both)} model): insan %{hi:.1f}, AI %{ai:.1f}. ")
            f.write("Hangisi daha zor: " + ("AI soruları" if ai < hi else "insan soruları") + ".\n")
        sat = [m for m in models if table["Genel"][m][0] >= 95]
        f.write(f"\n## Doygunluk kontrolü\n\n%95 üstü model sayısı: {len(sat)}/{len(models)}. "
                + ("Tüm modeller %95+: benchmark doymuş, zor soru ekle." if len(sat) == len(models) else "Benchmark doymamış.") + "\n")
        # Hiçbir modelin çözemediği / hepsinin çözdüğü sorular (vaka bazlı bulgu)
        per_q = defaultdict(list)
        for r in rows: per_q[r["soru_id"]].append(r["dogru_mu"])
        none_ = sorted(q for q, v in per_q.items() if sum(v) == 0)
        split = sorted(per_q, key=lambda q: abs(sum(per_q[q]) / len(per_q[q]) - 0.5))[:10]
        f.write(f"\n## Vaka bazlı\n\nHiçbir modelin çözemediği sorular ({len(none_)}): {', '.join(none_) or '—'}\n\n"
                f"Modelleri en çok ayıran 10 soru (≈ yarısı doğru): {', '.join(split)}\n")

    charts(rows, table, stats, order, os.path.join(a.outdir, "grafikler"))
    print(open(os.path.join(a.outdir, "ozet.md"), encoding="utf-8").read())
    print("Yazıldı: sonuclar.csv, ozet.md, grafikler/")

def charts(rows, table, stats, order, d):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    BLUE, ORANGE = "#257de0", "#f47230"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})
    def clean(ax):
        for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
        ax.tick_params(length=0)

    # 1) Model x kaynak (insan / AI) - yatay gruplu çubuk, değer etiketli
    ms = order[::-1]; y = np.arange(len(ms)); h = 0.36
    fig, ax = plt.subplots(figsize=(8.5, 0.55 * len(ms) + 1.6))
    for off, key, col, lab in [(h / 2 + 0.02, "İnsan", BLUE, "İnsan soruları"), (-h / 2 - 0.02, "AI", ORANGE, "AI soruları")]:
        v = [table[key][m][0] for m in ms]
        ax.barh(y + off, v, height=h, color=col, label=lab, zorder=3)
        for yi, vi in zip(y + off, v): ax.text(vi + 0.8, yi, f"{vi:.0f}", va="center", fontsize=8.5, color=INK2)
    ax.set_yticks(y); ax.set_yticklabels(ms); ax.set_xlim(0, 108); ax.set_xlabel("Doğruluk (%)")
    ax.xaxis.grid(True, color=GRID, zorder=0); clean(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    ax.set_title("Modellere göre doğruluk: insan ve AI soruları", loc="left", fontsize=12, pad=26)
    fig.tight_layout(); fig.savefig(f"{d}/dogruluk_model_kaynak.png", dpi=180); plt.close(fig)

    # 2) Model x zorluk ısı haritası (tek renk tonu, açık -> koyu)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    keys = ["Kolay", "Orta", "Zor", "1. mertebe yöntemler", "Modelleme", "2.+ mertebe"]
    M = np.array([[table[k][m][0] for k in keys] for m in order])
    fig, ax = plt.subplots(figsize=(9, 0.5 * len(order) + 1.6))
    ax.imshow(M, cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i in range(len(order)):
        for j in range(len(keys)):
            ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=9, color="#ffffff" if M[i, j] >= 55 else INK)
    ax.set_xticks(range(len(keys))); ax.set_xticklabels(keys); ax.set_yticks(range(len(order))); ax.set_yticklabels(order)
    ax.xaxis.tick_top(); clean(ax); ax.spines["bottom"].set_visible(False)
    ax.set_title("Zorluk ve kategoriye göre doğruluk (%)", loc="left", fontsize=12, pad=28)
    fig.tight_layout(); fig.savefig(f"{d}/dogruluk_zorluk_isi.png", dpi=180); plt.close(fig)

    # 3) Doğruluk vs doğru cevap başına maliyet (Task 4 · 04). Maliyet yoksa ortalama süre kullanılır.
    have_cost = any(stats[m]["per_correct"] for m in order)
    pts = [m for m in order if (stats[m]["per_correct"] if have_cost else stats[m]["sn"])]
    xs = [stats[m]["per_correct"] if have_cost else stats[m]["sn"] for m in pts]
    if pts:
        fig, ax = plt.subplots(figsize=(8, 5))
        acc = [table["Genel"][m][0] for m in pts]
        ax.scatter(xs, acc, s=70, color=BLUE, edgecolor="#ffffff", linewidth=2, zorder=3)
        for x, a_, m in zip(xs, acc, pts): ax.annotate(m, (x, a_), xytext=(6, 4), textcoords="offset points", fontsize=8.5, color=INK2)
        if have_cost and min(xs) > 0:
            ax.set_xscale("log")
            from matplotlib.ticker import FuncFormatter
            ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}"))
        ax.set_xlabel("Doğru cevap başına maliyet ($, log)" if have_cost else "Ortalama süre (sn/soru)")
        ax.set_ylabel("Genel doğruluk (%)"); ax.grid(True, color=GRID, zorder=0); clean(ax)
        ax.set_title("Doğruluk ve " + ("maliyet" if have_cost else "süre") + (" (ücretsiz modeller hariç)" if have_cost and len(pts) < len(order) else ""), loc="left", fontsize=12)
        fig.tight_layout(); fig.savefig(f"{d}/dogruluk_maliyet.png", dpi=180); plt.close(fig)

if __name__ == "__main__":
    main()
