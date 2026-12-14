# TeknoPazar Müşteri Destek Asistanı

T.C. Atatürk Üniversitesi, Mühendislik Fakültesi, Yazılım Mühendisliği Bölümü **Üretken Yapay Zekâ Dersi Dönem Projesi** kapsamında geliştirilen akıllı müşteri destek prototipidir.

> **Önemli Not:** TeknoPazar kurgusal bir online elektronik mağazasıdır. Uygulama gerçek ödeme, sipariş iptali veya canlı kargo takibi yapmaz; yalnızca örnek verilerle çalışır.

## Proje Yapısı

- `app.py`: Streamlit tabanlı web sohbet arayüzü ve oturum yönetimi.
- `assistant.py`: Google Gemini API (`google-genai`) istemcisi, sohbet geçmişi ve hata yönetimi.
- `order_lookup.py`: Python `re` ile `SP-XXXX` sipariş numarası çıkarımı, normalizasyon ve `siparisler.json` doğrulaması.
- `prompt.py`: Sistem promptları (`v1` taslak ve `v2` güçlendirilmiş sürüm) ve bağlam (context stuffing) biçimlendirme.
- `cli_demo.py`: 2. hafta teslimi için terminal üzerinden örnek/etkileşimli demo.
- `bilgi_bankasi.md`: Kargo, iade/değişim, garanti, ödeme kuralları ve 14 ürünlük katalog.
- `siparisler.json`: Farklı durumlardaki 1.000 örnek sipariş kaydı (`SP-1001` – `SP-2000`).
- `docs/prompt_changelog.md`: Rapor için `v1` -> `v2` sistem promptu iterasyon günlüğü.
- `tests/`: `pytest` birim testleri (`test_orders.py`, `test_prompt.py`) ve T1–T7 canlı senaryo koşucusu (`run_scenarios.py`).

## Kurulum

1. Sanal ortam oluşturup bağımlılıkları yükleyin:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. `.env.example` dosyasını `.env` olarak kopyalayın ve [Google AI Studio](https://aistudio.google.com/) üzerinden aldığınız ücretsiz API anahtarını ekleyin:
   ```env
   GEMINI_API_KEY=buraya_kendi_anahtarinizi_yazin
   GEMINI_MODEL=gemini-4-hydrogen
   ```
   > `.env` dosyası `.gitignore` içinde yer alır; teslim dosyalarına veya Git deposuna eklenmemelidir.

## Çalıştırma

### 1. Streamlit Web Arayüzü (Ana Uygulama)
```powershell
streamlit run app.py
```

### 2. Terminal Demosu (2. Hafta Teslimi)
```powershell
python cli_demo.py
python cli_demo.py --interactive
```

### 3. Otomatik Birim Testleri (API Anahtarı Gerektirmez)
```powershell
pytest -v
```

### 4. T1–T7 Canlı Test Senaryoları (3. Hafta Teslimi)
```powershell
python tests/run_scenarios.py --save
```
`--save` parametresi sonuçları rapor için `docs/test_results.md` dosyasına Markdown tablosu olarak kaydeder.
