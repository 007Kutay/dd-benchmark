# Diferansiyel Denklemler Benchmark

**NEXA Fellowship · Week 4 · Kutay Necdet Şen**

Diferansiyel denklemler dersinin notlarından hazırlanan, cevabı tek bir sayı olan **153 soruluk** bir benchmark ve **10 dil modelinin** bu benchmark'taki sonuçları.

> 🔒 **Sorular gizli, skorlar açık.** Soru metinleri, cevap anahtarı ve model cevapları bu repoda yok. Hepsi Hugging Face'teki gated dataset'te (erişim isteği ve manuel onayla açılıyor): **https://huggingface.co/datasets/007Kutay/dd-benchmark**

---

## Amaç

Week 3'te tek bir soruyla yapılan karşılaştırmada çoğu model tam puan aldı, yani tek soru modelleri birbirinden ayıramıyordu. Bu benchmark daha büyük bir soru setiyle iki soruya cevap arıyor:

1. Modeller lisans düzeyindeki bir dersin (diferansiyel denklemler) **çok adımlı hesap** sorularını ne kadar doğru çözüyor?
2. **İnsan soruları** (ders kitabından gelen, çözümü internette bulunan) ile **AI soruları** (yeni üretilmiş) arasında fark var mı? Modeller gerçekten çözüyor mu, yoksa ezberden mi cevaplıyor?

## Soru seti

| | Kolay (1) | Orta (2) | Zor (3) | Toplam |
|---|---|---|---|---|
| **İnsan** | 30 | 40 | 32 | **102** |
| **AI** | 17 | 17 | 17 | **51** |
| **Toplam** | 47 | 57 | 49 | **153** (zor oranı %32) |

| Kategori | İnsan (K/O/Z) | AI (K/O/Z) | Toplam |
|---|---|---|---|
| **1. mertebe çözüm yöntemleri** (ayrılabilir, lineer, tam, integrasyon çarpanı, homojen, Bernoulli, Riccati, Clairaut, Lagrange) | 15 / 22 / 19 | 10 / 10 / 10 | 86 |
| **Modelleme ve uygulama** (karışım tankı, soğuma, bozunma, yay-kütle, Euler yöntemi) | 5 / 6 / 4 | – | 15 |
| **2. ve yüksek mertebe** (mertebe düşürme, sabit katsayılı, belirsiz katsayılar, parametrelerin değişimi, Cauchy-Euler) | 10 / 12 / 9 | 7 / 7 / 7 | 52 |

> Konu tanımında "3 ders = 3 kategori" yazıyordu. Bu benchmark **tek bir derse** (diferansiyel denklemler) odaklandı. 3 kategori, bu dersin içindeki konu gruplarıdır.

**Kaynaklar**
- **İnsan (102 soru):** Dersin kaynağı olan M. Stibor *Differential Equations* ders notlarından 73 soru, Boyce & DiPrima *Elementary Differential Equations and BVP* (10. baskı) kitabından 29 soru. Sorular Türkçeye çevrildi. Cevabı genel çözüm olan sorulara başlangıç koşulu ve/veya değerlendirme noktası eklendi. Her sorunun kaynağı (sayfa ve problem no.) ile yapılan uyarlama dataset'te yazılı.
- **AI (51 soru):** Kendi el notlarımdaki 17 çözümlü örnekten, her biri için kolay, orta ve zor birer varyasyon üretildi (`kaynak=ai`).
- **Cevap anahtarı:** Bütün cevaplar modeller denenmeden **önce** yazıldı. Her cevap analitik çözümden bağımsız olarak bir sayısal ODE çözücüyle (scipy `solve_ivp`) kontrol edildi, kitaptaki cevap anahtarıyla da karşılaştırıldı. Kontrol sırasında notlarda bir yazım hatası bulundu (Stibor s.25).

## Yöntem

- **Her model aynı koşulda test edildi:** her soru için ayrı bir istek (yeni sohbet), aynı prompt, `temperature = 0`, `max_tokens = 8000`.
- **Prompt:**
  ```
  Aşağıdaki diferansiyel denklem sorusunu çöz. Çözüm adımlarını yazabilirsin, ancak son satırda
  yalnızca sayısal sonucu şu biçimde ver:
  CEVAP: <sayı>
  Sayıyı 4 ondalık basamağa yuvarla, ondalık ayırıcı olarak nokta kullan (ör. CEVAP: -0.3679).

  Soru: {soru}
  ```
- **Puanlama (kodla, ham çıktıdan):** Cevaptaki son `CEVAP:` satırındaki sayı okunur. `|model − anahtar| ≤ 0,001 · max(1, |anahtar|)` ise cevap doğru sayılır. `CEVAP:` satırı yoksa ya da sayı okunamıyorsa cevap yanlış sayılır (`format_hatasi`).
- **Koşum tarihi:** 25–27 Kasım 2026. Model sürümü, tarih ve erişim yolu her cevabın kaydında tutuldu.

## Modeller

| Model | Firma | Açık ağırlık | Erişim | Koşulan soru |
|---|---|---|---|---|
| gpt-oss-120b | OpenAI | ✓ | Groq (ücretsiz) | 153 |
| gpt-oss-20b | OpenAI | ✓ | Groq (ücretsiz) | 153 |
| qwen3.8-27b | Alibaba | ✓ | Groq (ücretsiz) | 153 |
| gemma-4-31b-it | Google | ✓ | Google AI Studio (ücretsiz) | 151 |
| gemma-4-26b-a4b-it | Google | ✓ | Google AI Studio (ücretsiz) | 153 |
| gemini-3.1-flash-lite | Google | | Google AI Studio (ücretsiz) | 153 |
| gemini-3.5-flash-lite | Google | | Google AI Studio (ücretsiz) | 153 |
| gemini-3.5-flash | Google | | Google AI Studio (ücretsiz) | **54 (kısmi)** |
| gemini-4-hydrogen | Google | | Google AI Studio (ücretsiz) | **28 (kısmi)** |
| llama3.2:3b | Meta | ✓ | Ollama, yerel (RTX 4060 Laptop) | 153 |

10 model, 4 firma, 6 açık ağırlıklı model. Benchmark'ın tamamı **ücretsiz** erişimle koşuldu. gemini-4-hydrogen ve gemini-3.5-flash iki gün üst üste ücretsiz günlük kotayı (HTTP 429) doldurduğu için kısmi koşuldu. Bu iki modelin skorları ağırlıklı olarak insan sorularından gelir, doğrudan karşılaştırılmamalıdır.

## Sonuçlar

| Model | Genel | İnsan | AI | Kolay | Orta | Zor | 1. mertebe | Modelleme | 2.+ mertebe | Format hatası |
|---|---|---|---|---|---|---|---|---|---|---|
| gpt-oss-120b | **98,0** | 98,0 | 98,0 | 100 | 100 | 93,9 | 96,5 | 100 | 100 | 1 |
| gemma-4-31b-it | **96,0** | 96,0 | 96,0 | 97,9 | 100 | 89,4 | 92,9 | 100 | 100 | 5 |
| qwen3.8-27b | **91,5** | 92,2 | 90,2 | 95,7 | 91,2 | 87,8 | 91,9 | 86,7 | 92,3 | 1 |
| gpt-oss-20b | **90,2** | 93,1 | 84,3 | 100 | 93,0 | 77,6 | 84,9 | 100 | 96,2 | 11 |
| gemini-3.1-flash-lite | **88,9** | 88,2 | 90,2 | 100 | 89,5 | 77,6 | 82,6 | 93,3 | 98,1 | 0 |
| gemini-3.5-flash-lite | **85,0** | 84,3 | 86,3 | 95,7 | 86,0 | 73,5 | 77,9 | 100 | 92,3 | 0 |
| gemma-4-26b-a4b-it | **56,2** | 51,0 | 66,7 | 74,5 | 64,9 | 28,6 | 57,0 | 26,7 | 63,5 | 65 |
| llama3.2:3b (yerel) | **0,7** | 0,0 | 2,0 | 2,1 | 0,0 | 0,0 | 1,2 | 0,0 | 0,0 | 135 |
| *gemini-3.5-flash (54 soru)* | *98,1* | *98,1* | – | *100* | *100* | *94,1* | *98,1* | – | – | *1* |
| *gemini-4-hydrogen (28 soru)* | *100* | *100* | – | *100* | *100* | *100* | *100* | – | – | *0* |

![İnsan ve AI soruları](grafikler/dogruluk_model_kaynak.png)
![Zorluk ve kategori](grafikler/dogruluk_zorluk_isi.png)
![Doğruluk ve süre](grafikler/dogruluk_maliyet.png)

### Yorum

Benchmark doymadı: tam koşulan 8 modelden yalnızca 2'si (gpt-oss-120b %98, gemma-4-31b %96) %95'in üstüne çıktı. Modelleri asıl ayıran **zor sorular** oldu. Kolay sorularda neredeyse tüm modeller %95–100 aldı. Zor sorularda ise doğruluk %29 ile %94 arasında dağıldı. En iyi model gpt-oss-120b. Hem en doğru hem en hızlı modellerden biri (soru başına 3,7 sn). gemma-4-31b doğrulukta onu yakalıyor, ama soru başına yaklaşık 150 sn harcıyor. Beklenmedik bir sonuç olarak **2. ve yüksek mertebe** kategorisi çoğu modelde 1. mertebeden daha kolay çıktı. Sebebi, 1. mertebe kategorisindeki Boyce sorularının "çözüm maksimumunu nerede alır", "hangi y₀ için sınırlı kalır" gibi denklemi çözdükten sonra ayrıca analiz gerektiren çok adımlı sorular olması. İnsan ve AI soruları ortalamada neredeyse eşit zorlukta çıktı (%75,4 ve %76,7). Model bazında ise farklar ters yönde: gpt-oss-20b insan sorularında daha iyi (%93 ve %84), gemma-4-26b AI sorularında (%51 ve %67). Küçük modellerin düşük skoru büyük ölçüde yanlış hesaptan değil, **cevaba hiç ulaşamamaktan** geliyor (aşağıda). Yani bu benchmark matematik bilgisinin yanında talimata uymayı ve verimli düşünmeyi de ölçüyor.

### En şaşırtıcı bulgu: küçük modeller yanlış hesaplamıyor, cevaba hiç ulaşamıyor

Aynı 8.000 token'lık bütçede bazı modeller düşünmeyi bitiremeden kesildi ya da `CEVAP:` satırını hiç yazmadı:

| Model | Format hatası / cevap | Ort. cevap uzunluğu (token) |
|---|---|---|
| llama3.2:3b | 135 / 153 (%88) | 5.460 |
| gemma-4-26b-a4b-it | 65 / 153 (%42) | 665 |
| gpt-oss-20b | 11 / 153 (%7) | 2.046 |
| gemma-4-31b-it | 5 / 151 (%3) | 657 |
| gpt-oss-120b | 1 / 153 (<%1) | 1.523 |

Aynı ailede büyük modeller çok daha verimli düşünüyor (gemma 31b ve 26b, gpt-oss 120b ve 20b). gemma-4-26b bir soruda 0,73205 sayısının "0,7320 mi 0,7321 mi" yuvarlanacağını tartışırken bütçeyi bitirdi. llama3.2:3b ise "Step 153, Step 154…" diye aynı cümleleri tekrarlayan bir döngüye girdi. Bir başka soruda da doğru sonucu (0,7358) buldu ama `CEVAP:` satırını yazmadı.

### Kontaminasyon testi (Task 4 · 02)

Gizli setten 10 soru (çoğu Boyce'tan) seçildi. Kelimeleri ve değişken adları değiştirildi (ör. x, y yerine s, u), matematiği ve cevabı aynı bırakıldı.

| Model | Orijinal | Kelimeleri değişmiş | Fark |
|---|---|---|---|
| gpt-oss-120b | 10/10 | 10/10 | 0 |
| gpt-oss-20b | 9/10 | 9/10 | 0 |
| gemini-3.1-flash-lite | 8/10 | 8/10 | 0 |
| gemini-3.5-flash-lite | 9/10 | 7/10 | −2 |
| qwen3.8-27b | 8/9 | 6/9 | −2 |
| **Toplam** | **44/49 (%90)** | **40/49 (%82)** | **−4** |

Sorular yeniden yazılınca toplam doğruluk %90'dan %82'ye düştü. Düşüş iki orta boy modelde ve çözümü kitapta veya notlarda bulunan zor sorularda toplandı (Boyce 2.1/28, 2.1/29 ve Stibor s.46'daki ceset sıcaklığı sorusu). En büyük model hiç etkilenmedi. Bu tablo ezberle uyumlu bir işaret, ama örneklem küçük (10 soru, 5 model) ve `temperature 0`'da bile bazı API'ler deterministik değil. Kesin bir sonuç için daha çok soru gerekir. (qwen'in 1 sorusu Groq token sınırı nedeniyle koşulamadı.)

### Yerel model (Task 6)

Aynı 30 soruda (3 kategori, 3 zorluk karışık, 10'u zor):

| Model | Doğruluk | sn/soru | Maliyet | Donanım / erişim |
|---|---|---|---|---|
| llama3.2:3b | %0 (0/30) | 73,0 | 0 TL | HP Victus 16 · i5-14500HX · 14 GB RAM · RTX 4060 Laptop 8 GB (%100 GPU) · model 2,6 GB · Ollama, internet yok |
| gemma-4-31b-it | %100 (30/30) | 118,5 | 0 TL | Google AI Studio, ücretsiz katman |
| gpt-oss-120b | %90 (27/30) | 3,9 | 0 TL | Groq, ücretsiz katman |
| gemini-3.1-flash-lite | %83 (25/30) | 22,3 | 0 TL | Google AI Studio, ücretsiz katman |

3 milyar parametreli yerel model "2+3 kaçtır" gibi tek adımlı sorularda doğru ve hızlı cevap veriyor, internet ve maliyet gerektirmiyor. Bu benchmark'taki çok adımlı hesaplarda ise yetmiyor: döngüye giriyor, cevabı tamamlayamıyor ve istenen biçime uymuyor. Böyle işler için büyük bulut modelleri gerekiyor. Yerel model gizlilik gerektiren, basit ve tek adımlı işler için uygun.

## Sınırlamalar

- **Claude ve GPT-6 ailesi yok.** Anthropic ve OpenAI'ın ücretsiz API'si olmadığı için dahil edilmedi. OpenAI yalnızca açık ağırlıklı gpt-oss modelleriyle temsil ediliyor. **Gemini 4 Carbon, Argon ve Neon** ücretsiz katmanda kota vermediği (HTTP 429) için hiç koşulamadı.
- AI sorularını Claude üretti ve Claude test edilmedi. Bu yüzden bir modelin kendi ürettiği sorularda avantajlı olup olmadığı ölçülmedi.
- Tek ders kullanıldı. "Modelleme" kategorisi küçük (15 soru) ve bu kategoride yalnızca insan soruları var.
- Her soru her modele bir kez soruldu. Sonuçlarda tekrar ölçümü yok.

## Nasıl koşulur

```bash
pip install matplotlib numpy
# sorular.csv'yi HF dataset'ten indir (erişim onayı gerekir)
export OPENROUTER_API_KEY=...        # ya da --base-url / --api-key ile Google AI Studio, Groq, Ollama
python run_benchmark.py --models models.txt
python score.py                      # sonuclar.csv, ozet.md, grafikler/
```

Ayrıntılar için: [KULLANIM.md](KULLANIM.md)

## Dosyalar

| Dosya | İçerik |
|---|---|
| `run_benchmark.py` | Modelleri OpenAI uyumlu API ile aynı koşulda koşar, yarıda kalırsa kaldığı yerden devam eder |
| `score.py` | Ham çıktıları kodla puanlar, tabloları ve grafikleri üretir |
| `grafikler/` | Sonuç grafikleri |
| ~~`sorular.csv`~~, ~~`sonuclar.csv`~~ | **Gizli.** Yalnızca HF gated dataset'te. `sonuclar.csv` model cevaplarını içerdiği için cevap anahtarını açığa çıkarır, bu yüzden repoya konmadı. |

**Bu makaleden faydalandım:** *An LLM benchmark is only useful for as long as it's hard* (DEV Community). Makaledeki "skor, soruların eğitim verisine sızmasıyla şişer" fikrinden yola çıkarak kontaminasyon testini yaptım: ders kitabından gelen soruları yeniden yazınca bazı modellerin doğruluğu düştü.
