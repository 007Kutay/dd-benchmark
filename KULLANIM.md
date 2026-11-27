# Benchmark koşum kiti

## 0. Kurulum
    pip install matplotlib numpy
`sorular.csv` dosyasını bu klasöre koy. (`.gitignore` onu GitHub'dan uzak tutar; ham çıktılar da soru metnini tekrar edebileceği için hariç.)

## 1. Erişim
- **OpenRouter** (en kolay, tek anahtarla tüm firmalar): openrouter.ai → Keys → anahtar oluştur. Birkaç dolar kredi yükle.
  153 soru × 10 model ≈ 1.530 istek. Ücretsiz modellerin günlük istek limiti var, kredi yüklemek bu limiti artırır.
      export OPENROUTER_API_KEY=sk-or-...
- **Gemini** ücretsiz: Google AI Studio anahtarıyla `--base-url https://generativelanguage.googleapis.com/v1beta/openai --api-key $GEMINI_API_KEY`
- **Yerel (Task 6)**: Ollama kurulu ve model indirilmişken `--base-url http://localhost:11434/v1 --api-key ollama`

## 2. Önce küçük deneme (5 soru, 1 model)
    python run_benchmark.py --model <model-id> --limit 5
    python score.py
`ozet.md` ve `format_hatasi` sayısına bak. Model CEVAP satırını yazıyor mu?

## 3. Tam koşum
    python run_benchmark.py --models models.txt --workers 4
Yarıda kesilirse aynı komutu tekrar çalıştır: biten (model, soru) çiftleri atlanır.
Ayarlar her modelde aynı: aynı prompt, temperature 0, her soru ayrı istek (yeni sohbet). Tarih, model sürümü ve erişim yolu her satıra kaydedilir.

## 4. Puanlama ve grafikler
    python score.py
Çıktılar:
- `sonuclar.csv`: soru_id, model, cevap, dogru_mu, sure_sn, tahmini_maliyet, not (görevdeki format)
- `ozet.md`: model × (insan/AI, zorluk, alt kategori) skor tablosu, maliyet tablosu, doygunluk kontrolü, vaka bazlı bulgular. README'ye kopyala.
- `grafikler/dogruluk_model_kaynak.png`: insan ve AI soruları (Task 3: "hangisi daha zor?")
- `grafikler/dogruluk_zorluk_isi.png`: model × zorluk ısı haritası
- `grafikler/dogruluk_maliyet.png`: doğruluk ve doğru cevap başına maliyet (Task 4 · 04)

## 5. Task 6: yerel model, 30 soru
    ollama pull qwen2.5:7b
    python run_benchmark.py --model qwen2.5:7b --base-url http://localhost:11434/v1 --api-key ollama --sample30 --workers 1 --not "Ollama yerel"
    python run_benchmark.py --models en_iyi_bulut.txt --sample30     # aynı 30 soru, en iyi bulut modeli
    python score.py
`--sample30` her seferinde aynı 30 soruyu seçer (alt kategori × zorluk karışık, seed 42).

## 6. Task 4 seçmeli: 05 · Tekrar (kararsızlık)
Aynı 20 soruyu 3 kez koşmak için çıktı dosyasını değiştir:
    for i in 1 2 3; do python run_benchmark.py --models models.txt --ids IN-001,...,IN-020 --out tekrar_$i.jsonl; done
