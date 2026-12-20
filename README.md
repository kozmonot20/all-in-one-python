# ⚡ All-in-One Sistem & Yerel AI Asistanı

Windows için geliştirilmiş; sistem optimizasyonu, donanımsal güç yönetimi, ağ araçları, hızlı pano şablonları ve yerel yapay zeka desteğini tek bir modern koyu tema (Dark UI) arayüzünde birleştiren masaüstü uygulamasıdır.

[![Windows İndir](https://shields.io)](https://github.com/kozmonot20/all-in-one-python/releases/download/v1.0.0/AllInOneAssistant.exe)


---

## ✨ Özellikler

* **📊 Canlı Sistem Monitörü:** Anlık CPU (%), RAM (GB / %) ve batarya/şarj durumunu gerçek zamanlı takip eder.
* **🤖 Yerel AI Asistanı (`qwen2:0.5b`):** İnternet bağlantısına ihtiyaç duymadan yerel Ollama servisi üzerinden sorularınızı yanıtlar.
* **🔋 Donanımsal Güç Yönetimi:** Tek tıkla Windows güç planları (*Maksimum Performans*, *Dengeli*, *Süper Tasarruf*) arasında geçiş yapar.
* **🎮 FPS Boost:** Oyun veya yüksek performans gerektiren anlarda arka planda kaynak tüketen gereksiz Windows süreçlerini (OneDrive, Teams, SearchIndexer vb.) sonlandırır.
* **🧹 Tek Tık TEMP Temizleyici:** Windows ve kullanıcı `TEMP` klasörlerindeki gereksiz geçici dosyaları temizleyerek açılan alanı (MB) raporlar.
* **🌐 İnternet & Ağ Araçları:** Entegre hız testi (İndirme / Yükleme / Ping) ve tek tıkla DNS önbelleği sıfırlama (`ipconfig /flushdns`).
* **📋 Tek Tık Pano Şablonları:** Sık kullanılan IBAN, adres ve e-posta bilgilerini tek tıkla panoya kopyalar.

---

## 🚀 Kurulum ve Kullanım

### Seçenek 1: Hazır `.exe` ile Çalıştırma (Önerilen)
Python kurulumuna gerek yoktur. Yukarıdaki **Windows İndir** butonuna tıklayarak `AllInOneAssistant.exe` dosyasını indirebilir ve doğrudan çalıştırabilirsiniz.

### Seçenek 2: Kaynak Koddan Çalıştırma
```bash
git clone https://github.com/kozmonot20/all-in-one-python
cd all-in-one-python
pip install psutil ollama speedtest-cli
python app.py
```

### 🤖 Yapay Zeka Özelliği İçin Not
Yerel AI asistanını kullanabilmek için bilgisayarınızda [Ollama](https://ollama.com) kurulu olmalı ve terminalde aşağıdaki komut bir kez çalıştırılarak model indirilmiş olmalıdır:
```bash
ollama run qwen2:0.5b
```
