import sys
import io

# PyInstaller --noconsole çökme koruması (speedtest-cli fileno hatasını önler)
if sys.stdout is None:
    sys.stdout = io.StringIO()
if sys.stderr is None:
    sys.stderr = io.StringIO()

import os
import shutil
import tempfile
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
import psutil

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

try:
    import speedtest
    SPEEDTEST_AVAILABLE = True
except ImportError:
    SPEEDTEST_AVAILABLE = False

# --- MODERN KOYU TEMA RENKLERİ ---
BG_MAIN = "#0f172a"
BG_CARD = "#1e293b"
BG_INPUT = "#0b1120"
FG_PRIMARY = "#f8fafc"
FG_SECONDARY = "#94a3b8"
ACCENT_BLUE = "#3b82f6"
ACCENT_GREEN = "#10b981"
ACCENT_RED = "#ef4444"
ACCENT_PURPLE = "#8b5cf6"
ACCENT_AMBER = "#f59e0b"

# Windows Güç Planları
POWER_PLANS = {
    "Maksimum Performans": "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
    "Dengeli": "381b4222-f694-41f0-9685-ff5bb260df2e",
    "Süper Tasarruf": "a1841308-3541-4fab-bc81-f71556f20b4a"
}

# Kapatılacak Arka Plan Süreçleri
TARGET_BLOAT_PROCESSES = [
    "OneDrive.exe",
    "Teams.exe",
    "ms-teams.exe",
    "SearchIndexer.exe",
    "YourPhone.exe",
    "PhoneExperienceHost.exe",
    "SkypeApp.exe",
    "GameBarPresenceWriter.exe"
]

# Tek Tık Pano Şablonları
CLIPBOARD_TEMPLATES = {
    "IBAN Kopyala": "TR00 0000 0000 0000 0000 0000 00 - Ad Soyad",
    "Adres Kopyala": "Örnek Mah. Teknoloji Cad. No:1 Çorlu/Tekirdağ",
    "E-Posta Kopyala": "ornek.kullanici@email.com"
}
class AllInOneApp:
    def __init__(self, root):
        self.root = root
        self.root.title("All-in-One Sistem & AI Asistanı")
        self.root.geometry("920x720")
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(False, False)

        self.setup_ui()
        self.update_system_monitor()

    def setup_ui(self):
        # 1. Üst Kart: Canlı Sistem Monitörü
        top_frame = tk.Frame(self.root, bg=BG_CARD, padx=15, pady=12, highlightbackground="#334155", highlightthickness=1)
        top_frame.pack(fill="x", padx=15, pady=(15, 10))

        title_lbl = tk.Label(top_frame, text="⚡ SİSTEM MONİTÖRÜ", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=ACCENT_BLUE)
        title_lbl.pack(side="left")

        stats_frame = tk.Frame(top_frame, bg=BG_CARD)
        stats_frame.pack(side="right")

        self.cpu_label = tk.Label(stats_frame, text="CPU: %0.0", font=("Consolas", 11, "bold"), bg=BG_CARD, fg=FG_PRIMARY)
        self.cpu_label.pack(side="left", padx=15)

        self.ram_label = tk.Label(stats_frame, text="RAM: 0.0 / 0.0 GB (%0)", font=("Consolas", 11, "bold"), bg=BG_CARD, fg=ACCENT_GREEN)
        self.ram_label.pack(side="left", padx=15)

        self.bat_label = tk.Label(stats_frame, text="Batarya: Kontrol ediliyor...", font=("Consolas", 11, "bold"), bg=BG_CARD, fg=ACCENT_AMBER)
        self.bat_label.pack(side="left", padx=(15, 0))

        # Ana 2 Sütunlu Alan
        content_frame = tk.Frame(self.root, bg=BG_MAIN)
        content_frame.pack(fill="both", expand=True, padx=15, pady=5)

        left_col = tk.Frame(content_frame, bg=BG_MAIN, width=430)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right_col = tk.Frame(content_frame, bg=BG_MAIN, width=430)
        right_col.pack(side="right", fill="both", expand=True, padx=(8, 0))

        # Sol Kart 1: Güç Yönetimi
        power_card = self.create_card(left_col, "🔋 GÜÇ YÖNETİMİ & TASARRUF")
        btn_power_frame = tk.Frame(power_card, bg=BG_CARD)
        btn_power_frame.pack(fill="x", pady=5)

        self.create_btn(btn_power_frame, "🚀 Maks. Performans", ACCENT_RED, lambda: self.set_power_plan("Maksimum Performans")).pack(side="left", expand=True, fill="x", padx=2)
        self.create_btn(btn_power_frame, "⚖️ Dengeli", ACCENT_BLUE, lambda: self.set_power_plan("Dengeli")).pack(side="left", expand=True, fill="x", padx=2)
        self.create_btn(btn_power_frame, "🌿 Süper Tasarruf", ACCENT_GREEN, lambda: self.set_power_plan("Süper Tasarruf")).pack(side="left", expand=True, fill="x", padx=2)

        # Sol Kart 2: Performans & TEMP Temizleyici
        opt_card = self.create_card(left_col, "🛠️ PERFORMANS & BAKIM")
        self.create_btn(opt_card, "🎮 FPS Boost (Arka Plan Uygulamalarını Kapat)", ACCENT_PURPLE, self.run_fps_boost).pack(fill="x", pady=4)
        self.create_btn(opt_card, "🧹 Tek Tık TEMP Temizleyici (Gereksiz Dosyaları Sil)", ACCENT_AMBER, self.clean_temp_files).pack(fill="x", pady=4)

        # Sol Kart 3: İnternet & Ağ
        net_card = self.create_card(left_col, "🌐 İNTERNET & AĞ ARAÇLARI")
        net_btn_frame = tk.Frame(net_card, bg=BG_CARD)
        net_btn_frame.pack(fill="x", pady=4)

        self.speed_btn = self.create_btn(net_btn_frame, "⚡ Hız Testi Başlat", ACCENT_BLUE, self.start_speedtest_thread)
        self.speed_btn.pack(side="left", expand=True, fill="x", padx=2)
        self.create_btn(net_btn_frame, "🔄 DNS Önbelleği Temizle", "#475569", self.flush_dns).pack(side="left", expand=True, fill="x", padx=2)

        self.net_status_lbl = tk.Label(net_card, text="İndirme: -- Mbps | Yükleme: -- Mbps | Ping: -- ms", font=("Segoe UI", 9), bg=BG_CARD, fg=FG_SECONDARY)
        self.net_status_lbl.pack(anchor="w", pady=(5, 0))

        # Sol Kart 4: Tek Tık Pano
        clip_card = self.create_card(left_col, "📋 TEK TIK PANO ŞABLONLARI")
        clip_btn_frame = tk.Frame(clip_card, bg=BG_CARD)
        clip_btn_frame.pack(fill="x", pady=4)

        for label, text_val in CLIPBOARD_TEMPLATES.items():
            self.create_btn(clip_btn_frame, label, "#334155", lambda t=text_val, l=label: self.copy_to_clipboard(t, l)).pack(side="left", expand=True, fill="x", padx=2)

        # Sağ Kart: Yerel AI Asistanı
        ai_card = self.create_card(right_col, "🤖 YEREL AI ASİSTANI (qwen2:0.5b)", expand=True)
        self.chat_display = scrolledtext.ScrolledText(ai_card, wrap=tk.WORD, bg=BG_INPUT, fg=FG_PRIMARY, font=("Segoe UI", 10), relief="flat", padx=10, pady=10, state="disabled")
        self.chat_display.pack(fill="both", expand=True, pady=(5, 10))
        self.append_chat("Sistem", "Merhaba! Yerel Ollama (qwen2:0.5b) asistanı hazır. Sorunu aşağıya yazabilirsin.")

        input_frame = tk.Frame(ai_card, bg=BG_CARD)
        input_frame.pack(fill="x")

        self.ai_input = tk.Entry(input_frame, bg=BG_INPUT, fg=FG_PRIMARY, insertbackground=FG_PRIMARY, font=("Segoe UI", 10), relief="flat")
        self.ai_input.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
        self.ai_input.bind("<Return>", lambda event: self.send_ai_prompt())

        self.ai_send_btn = self.create_btn(input_frame, "Gönder", ACCENT_PURPLE, self.send_ai_prompt)
        self.ai_send_btn.pack(side="right")

        # Alt Durum Çubuğu
        self.status_bar = tk.Label(self.root, text="Hazır.", font=("Segoe UI", 9), bg="#0b1120", fg=FG_SECONDARY, anchor="w", padx=15, pady=5)
        self.status_bar.pack(fill="x", side="bottom")

    def create_card(self, parent, title, expand=False):
        card = tk.Frame(parent, bg=BG_CARD, padx=14, pady=12, highlightbackground="#334155", highlightthickness=1)
        card.pack(fill="both" if expand else "x", expand=expand, pady=(0, 12))
        lbl = tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=FG_PRIMARY)
        lbl.pack(anchor="w", pady=(0, 6))
        return card

    def create_btn(self, parent, text, color, command):
        return tk.Button(parent, text=text, bg=color, fg="#ffffff", activebackground="#475569", activeforeground="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=10, pady=6, command=command)

    def set_status(self, msg):
        self.status_bar.config(text=f"Durum: {msg}")

    def update_system_monitor(self):
        try:
            cpu_pct = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory()
            ram_used_gb = ram.used / (1024 ** 3)
            ram_total_gb = ram.total / (1024 ** 3)

            self.cpu_label.config(text=f"CPU: %{cpu_pct:.1f}")
            self.ram_label.config(text=f"RAM: {ram_used_gb:.1f}/{ram_total_gb:.1f} GB (%{ram.percent:.0f})")

            battery = psutil.sensors_battery()
            if battery:
                plug_status = "⚡ Şarjda" if battery.power_plugged else "🔋 Pilde"
                self.bat_label.config(text=f"{plug_status}: %{battery.percent}")
            else:
                self.bat_label.config(text="🔌 Masaüstü (Pil Yok)")
        except Exception:
            pass

        self.root.after(1500, self.update_system_monitor)
    def set_power_plan(self, plan_name):
        guid = POWER_PLANS.get(plan_name)
        if not guid:
            return
        try:
            subprocess.run(["powercfg", "/setactive", guid], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
            self.set_status(f"Güç planı '{plan_name}' olarak ayarlandı.")
            if plan_name == "Süper Tasarruf":
                killed = self.kill_bloat_processes()
                messagebox.showinfo("Süper Tasarruf Aktif", f"Güç planı değiştirildi ve {killed} gereksiz arka plan süreci kapatıldı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Güç planı değiştirilemedi (Yönetici izni gerekebilir):\n{e}")

    def kill_bloat_processes(self):
        killed_count = 0
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] in TARGET_BLOAT_PROCESSES:
                    proc.kill()
                    killed_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        return killed_count

    def run_fps_boost(self):
        killed = self.kill_bloat_processes()
        self.set_status(f"FPS Boost tamamlandı: {killed} arka plan süreci kapatıldı.")
        messagebox.showinfo("FPS Boost", f"İşlem tamamlandı!\nKapatılan gereksiz arka plan süreci sayısı: {killed}")

    def clean_temp_files(self):
        temp_dirs = [
            tempfile.gettempdir(),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Temp")
        ]
        freed_bytes = 0
        deleted_files = 0

        for folder in set(temp_dirs):
            if not os.path.exists(folder):
                continue
            for item in os.listdir(folder):
                item_path = os.path.join(folder, item)
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        size = os.path.getsize(item_path)
                        os.unlink(item_path)
                        freed_bytes += size
                        deleted_files += 1
                    elif os.path.isdir(item_path):
                        size = self.get_dir_size(item_path)
                        shutil.rmtree(item_path, ignore_errors=True)
                        freed_bytes += size
                        deleted_files += 1
                except Exception:
                    continue

        freed_mb = freed_bytes / (1024 * 1024)
        self.set_status(f"TEMP temizlendi: {freed_mb:.2f} MB alan açıldı.")
        messagebox.showinfo("TEMP Temizleyici", f"Temizlik tamamlandı!\n\nSilinen öğe: {deleted_files}\nAçılan alan: {freed_mb:.2f} MB")

    def get_dir_size(self, path):
        total = 0
        for dirpath, _, filenames in os.walk(path):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if not os.path.islink(fp):
                    try:
                        total += os.path.getsize(fp)
                    except Exception:
                        pass
        return total

    def flush_dns(self):
        try:
            subprocess.run(["ipconfig", "/flushdns"], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
            self.set_status("DNS önbelleği başarıyla temizlendi.")
            messagebox.showinfo("DNS Temizlendi", "Windows DNS çözücü önbelleği başarıyla sıfırlandı.")
        except Exception as e:
            messagebox.showerror("Hata", f"DNS temizlenemedi:\n{e}")

    def start_speedtest_thread(self):
        if not SPEEDTEST_AVAILABLE:
            messagebox.showerror("Eksik Modül", "speedtest-cli kütüphanesi yüklü değil!")
            return
        self.speed_btn.config(state="disabled", text="⏳ Test Yapılıyor...")
        self.set_status("İnternet hız testi yapılıyor, lütfen bekleyin...")
        threading.Thread(target=self.run_speedtest, daemon=True).start()

    def run_speedtest(self):
        try:
            st = speedtest.Speedtest(secure=True)
            st.get_best_server()
            download_mbps = st.download() / 1_000_000
            upload_mbps = st.upload() / 1_000_000
            ping_ms = st.results.ping

            result_text = f"İndirme: {download_mbps:.1f} Mbps | Yükleme: {upload_mbps:.1f} Mbps | Ping: {ping_ms:.0f} ms"
            self.root.after(0, lambda: self.net_status_lbl.config(text=result_text, fg=ACCENT_GREEN))
            self.root.after(0, lambda: self.set_status("Hız testi tamamlandı."))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Hız Testi Hatası", f"Test başarısız oldu:\n{e}"))
            self.root.after(0, lambda: self.set_status("Hız testi başarısız."))
        finally:
            self.root.after(0, lambda: self.speed_btn.config(state="normal", text="⚡ Hız Testi Başlat"))

    def copy_to_clipboard(self, text, label_name):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        self.set_status(f"'{label_name}' panoya kopyalandı!")

    def append_chat(self, sender, message):
        self.chat_display.config(state="normal")
        self.chat_display.insert(tk.END, f"[{sender}]: {message}\n\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state="disabled")

    def send_ai_prompt(self):
        prompt = self.ai_input.get().strip()
        if not prompt:
            return
        if not OLLAMA_AVAILABLE:
            messagebox.showerror("Eksik Modül", "ollama kütüphanesi yüklü değil!")
            return

        self.ai_input.delete(0, tk.END)
        self.append_chat("Sen", prompt)
        self.ai_send_btn.config(state="disabled", text="...")
        self.set_status("AI yanıtı bekleniyor (qwen2:0.5b)...")
        threading.Thread(target=self.query_ollama, args=(prompt,), daemon=True).start()

    def query_ollama(self, prompt):
        try:
            response = ollama.chat(model="qwen2:0.5b", messages=[{"role": "user", "content": prompt}])
            answer = response["message"]["content"]
            self.root.after(0, lambda: self.append_chat("AI", answer))
            self.root.after(0, lambda: self.set_status("AI yanıtladı."))
        except Exception as e:
            err_msg = f"Ollama bağlantı hatası (Ollama servisinin arka planda çalıştığından emin olun): {e}"
            self.root.after(0, lambda: self.append_chat("Hata", err_msg))
            self.root.after(0, lambda: self.set_status("AI hatası."))
        finally:
            self.root.after(0, lambda: self.ai_send_btn.config(state="normal", text="Gönder"))


if __name__ == "__main__":
    root = tk.Tk()
    app = AllInOneApp(root)
    root.mainloop()
