# Streamlit Community Cloud Yayın Rehberi

Bu klasör, mevcut **Python + Streamlit** kodunun hiçbir değişiklik gerektirmeden ücretsiz olarak **Streamlit Community Cloud** üzerinde yayınlanması için hazırlanmıştır.

## Adım Adım Yayınlama
1. Bu klasörün (`deploy_streamlit/`) içeriğini yeni bir **GitHub** deposuna yükleyin (`.env` dosyası **yoktur** ve eklenmemelidir).
2. [share.streamlit.io](https://share.streamlit.io) adresine GitHub hesabınızla giriş yapıp **Create app** butonuna tıklayın.
3. Deponuzu, dalınızı (`main`) ve ana dosya olarak **`app.py`** dosyasını seçin.
4. **Advanced settings -> Secrets** alanına aşağıdakini yapıştırın:
   ```toml
   GEMINI_API_KEY = "buraya_kendi_gemini_api_anahtarinizi_yazin"
   GEMINI_MODEL = "gemini-4-hydrogen"
   ```
5. **Deploy** butonuna basın; birkaç dakika içinde canlı `https://...streamlit.app` adresiniz hazır olur.
