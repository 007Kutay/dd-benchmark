# Diferansiyel Denklemler Benchmark

**NEXA Fellowship · Week 4 · Kutay Necdet Şen**

Ders notlarındaki diferansiyel denklemler konusundan hazırlanan, cevabı tek bir sayı olan 153 soruluk bir benchmark. Soru setiyle 10 dil modeli test edildi.

> 🔒 **Sorular gizli, skorlar açık.** Soru metinleri ve cevap anahtarı bu repoda yer almaz. Onlar yalnızca Hugging Face'teki gated dataset'te: **[{{HF_LINK}}]({{HF_LINK}})** (erişim isteği + manuel onay).

---

## Amaç

Week 3'te tek bir soruyla modelleri karşılaştırınca çoğu model tam puan aldı, yani tek soru modelleri birbirinden ayırmıyordu. Bu benchmark daha geniş bir soru setiyle iki şeyi ölçüyor:

1. Modeller bir lisans dersinin (diferansiyel denklemler) **çok adımlı hesap** sorularını ne kadar doğru çözüyor?
2. Ders kitabından gelen (internette çözümleri bulunan) **insan soruları** ile yeni üretilmiş **AI soruları** arasında fark var mı? Ezber mi, gerçek çözüm mü?

## Soru seti

| | Kolay (1) | Orta (2) | Zor (3) | Toplam |
|---|---|---|---|---|
| **İnsan** | 30 | 40 | 32 | **102** |
| **AI** | 17 | 17 | 17 | **51** |
| **Toplam** | 47 | 57 | 49 | **153** (zor oranı %32) |

**Kategoriler** (tek ders, 3 konu kategorisi):

| Kategori | İnsan (K/O/Z) | AI (K/O/Z) | Toplam |
|---|---|---|---|
| 1. mertebe çözüm yöntemleri (ayrılabilir, lineer, tam, homojen, Bernoulli, Riccati…) | 15 / 22 / 19 | 10 / 10 / 10 | 86 |
| Modelleme ve uygulama (karışım, soğuma, bozunma, yay-kütle, Euler yöntemi) | 5 / 6 / 4 | 0 / 0 / 0 | 15 |
| 2. ve yüksek mertebe (mertebe düşürme, sabit katsayılı, belirsiz katsayılar, parametrelerin değişimi, Cauchy-Euler) | 10 / 12 / 9 | 7 / 7 / 7 | 52 |

**Kaynaklar**
- **İnsan (102):** Dersin kaynağı olan M. Stibor *Differential Equations* ders notlarından 73 soru, Boyce & DiPrima *Elementary Differential Equations and BVP* (10. baskı) kitabından 29 soru. Soru metinleri Türkçeye çevrildi. Genel çözüm isteyen sorulara başlangıç koşulu ve/veya değerlendirme noktası eklendi. Her sorunun kaynağı (sayfa/problem no.) ve yapılan uyarlama dataset'te ayrı sütunlarda yazılı.
- **AI (51):** Kendi el notlarımdaki 17 çözümlü örnekten, her biri için kolay/orta/zor birer varyasyon olacak şekilde AI'a ürettirildi (`kaynak=ai`).
- **Cevap anahtarı:** Tüm cevaplar modeller denenmeden **önce** yazıldı. Her cevap analitik çözümden bağımsız olarak sayısal ODE çözücüyle (scipy `solve_ivp`) doğrulandı. Kitaptaki cevap anahtarıyla da karşılaştırıldı. Kontrol sırasında notlarda bir yazım hatası bulundu (Stibor s.25) ve tutarlı hali kullanıldı.

## Yöntem

- **Aynı koşul:** Her model, her soru için **ayrı bir istek** (yeni sohbet), aynı prompt, `temperature = 0`, `max_tokens = 8000`.
- **Prompt:**
  ```
  Aşağıdaki diferansiyel denklem sorusunu çöz. Çözüm adımlarını yazabilirsin, ancak son satırda
  yalnızca sayısal sonucu şu biçimde ver:
  CEVAP: <sayı>
  Sayıyı 4 ondalık basamağa yuvarla, ondalık ayırıcı olarak nokta kullan (ör. CEVAP: -0.3679).

  Soru: {soru}
  ```
- **Puanlama (kodla, ham çıktıdan):** Son `CEVAP:` satırındaki sayı okunur. `|model − anahtar| ≤ 0,001 · max(1, |anahtar|)` ise doğru sayılır. `CEVAP:` satırı yoksa ya da sayı okunamıyorsa yanlış sayılır (`format_hatasi`).
- **Koşum tarihi:** 25–27 Kasım 2026. Model sürümü, tarih ve erişim yolu `sonuclar.csv`'nin `not` sütununda.

## Modeller

| Model | Firma | Açık ağırlık | Erişim |
|---|---|---|---|
| gemini-4-hydrogen | Google | | Google AI Studio (ücretsiz) |
| gemini-3.5-flash | Google | | Google AI Studio (ücretsiz) |
| gemini-3.5-flash-lite | Google | | Google AI Studio (ücretsiz) |
| gemini-3.1-flash-lite | Google | | Google AI Studio (ücretsiz) |
| gemma-4-31b-it | Google | ✓ | Google AI Studio (ücretsiz) |
| gemma-4-26b-a4b-it | Google | ✓ | Google AI Studio (ücretsiz) |
| gpt-oss-120b | OpenAI | ✓ | Groq (ücretsiz) |
| gpt-oss-20b | OpenAI | ✓ | Groq (ücretsiz) |
| qwen3.8-27b | Alibaba | ✓ | Groq (ücretsiz) |
| llama3.2:3b | Meta | ✓ | Ollama, yerel (RTX 4060 Laptop) |

10 model, 4 firma, 6 açık ağırlıklı model. Benchmark tamamen **ücretsiz** erişimle koşuldu.

## Sonuçlar

{{SKOR_TABLOSU}}   <!-- ozet.md'deki "Skor tablosu" buraya -->

![İnsan ve AI soruları](grafikler/dogruluk_model_kaynak.png)
![Zorluk ve kategori](grafikler/dogruluk_zorluk_isi.png)
![Doğruluk ve süre](grafikler/dogruluk_maliyet.png)

### Yorum

{{YORUM_8_10_CUMLE}}

### Öne çıkan bulgu: Küçük modeller cevaba ulaşamıyor

Aynı 8.000 token bütçesinde bazı küçük modeller düşünmeyi bitiremeden kesildi ve `CEVAP:` satırını hiç yazamadı:

| Model | Bütçe aşımı / cevap |
|---|---|
| gemma-4-26b-a4b-it | {{G26}} |
| gpt-oss-20b | {{G20}} |
| gemma-4-31b-it | {{G31}} |
| gpt-oss-120b | {{G120}} |

Aynı ailede büyük model çok daha verimli düşünüyor. Küçük modellerin hatalarının önemli bir kısmı yanlış hesaptan değil, sonuca hiç varamamaktan geliyor. Örneğin gemma-4-26b bir soruda 0,73205'in nasıl yuvarlanacağını tartışırken kesildi.

### Kontaminasyon testi (Task 4 · 02)

Gizli setten 10 soru (çoğu Boyce'tan) kelimeleri ve değişken adları değiştirilerek, matematiği ve cevabı aynı bırakılarak tekrar soruldu.

{{KONTAM_TABLOSU}}

## Sınırlamalar

- **Claude ve GPT-6 ailesi yok.** Anthropic ve OpenAI'ın ücretsiz API'si olmadığı için dahil edilmedi. OpenAI yalnızca açık ağırlıklı gpt-oss modelleriyle temsil ediliyor. **Gemini 4 Carbon/Argon/Neon** ücretsiz katmanda kota vermediği (HTTP 429) için koşulamadı.
- **AI sorularını üreten model (Claude) test edilmedi.** Bu yüzden "kendi ürettiği soruda avantaj" etkisi ölçülmedi.
- Tek ders kullanıldı. 3 kategori ders içi konulardır. "Modelleme" kategorisi küçüktür (15 soru, hepsi insan).
- İnsan soruları yaygın ders kaynaklarından geldiği için eğitim verisinde bulunabilir (bkz. kontaminasyon testi).
- `temperature = 0`'da bile bazı API'ler deterministik değildir. Her soru bir kez soruldu.

## Nasıl koşulur

```bash
pip install matplotlib numpy
# sorular.csv'yi HF dataset'ten indir (erişim onayı gerekir)
export OPENROUTER_API_KEY=...        # ya da --base-url / --api-key ile Google AI Studio, Groq, Ollama
python run_benchmark.py --models models.txt
python score.py                      # sonuclar.csv, ozet.md, grafikler/
```

Ayrıntılar: [KULLANIM.md](KULLANIM.md)

## Dosyalar

| Dosya | İçerik |
|---|---|
| `run_benchmark.py` | Modelleri OpenAI uyumlu API ile aynı koşulda koşar. Kaldığı yerden devam eder. |
| `score.py` | Ham çıktıdan kodla puanlar, tablo ve grafik üretir. |
| `grafikler/` | Sonuç grafikleri |
| ~~`sorular.csv`~~, ~~`sonuclar.csv`~~ | **Gizli.** Yalnızca HF gated dataset'te. `sonuclar.csv` modellerin cevaplarını içerir, cevap anahtarını dolaylı olarak açığa çıkaracağı için repoda yok. |
