import customtkinter as ctk
from customtkinter import CTkImage, CTkFont
from tkinter import filedialog, messagebox
from yt_dlp import YoutubeDL
import threading
import requests
from io import BytesIO
from PIL import Image
import os

ffmpeg_path = r"C:\Users\Talha\Downloads\ffmpeg-7.1.1-essentials_build\ffmpeg-7.1.1-essentials_build\bin"
os.environ["PATH"] += os.pathsep + ffmpeg_path

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class YTDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("YouTube MP3 İndirici")
        self.geometry("650x480")
        self.resizable(False, False)
        self.center_window()

        self.url_var = ctk.StringVar()
        self.folder_path = None
        self.video_info = None
        self.thumb_img = None

        self.build_gui()

    def center_window(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        ws = self.winfo_screenwidth()
        hs = self.winfo_screenheight()
        x = (ws // 2) - (w // 2)
        y = (hs // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def build_gui(self):
        label_font = CTkFont(family="Segoe UI", size=14, weight="bold")
        info_font = CTkFont(family="Segoe UI", size=12)

        ctk.CTkLabel(self, text="Video URL:", font=label_font).pack(pady=(15,5))
        url_entry = ctk.CTkEntry(self, textvariable=self.url_var, width=520, font=info_font)
        url_entry.pack(pady=(0, 10))

        info_frame = ctk.CTkFrame(self, width=600, height=160)
        info_frame.pack(pady=5)
        info_frame.pack_propagate(False)

        self.thumbnail_label = ctk.CTkLabel(info_frame, text="Thumbnail burada gösterilecek", width=150, height=90)
        self.thumbnail_label.pack(side="left", padx=10)

        info_text_frame = ctk.CTkFrame(info_frame, width=400)
        info_text_frame.pack(side="left", padx=10, fill="both", expand=True)

        self.title_label = ctk.CTkLabel(info_text_frame, text="Başlık: -", font=label_font, wraplength=380, justify="left")
        self.title_label.pack(anchor="w", pady=(0,5))

        self.duration_label = ctk.CTkLabel(info_text_frame, text="Süre: -", font=info_font)
        self.duration_label.pack(anchor="w", pady=(0,3))

        self.size_label = ctk.CTkLabel(info_text_frame, text="Boyut: -", font=info_font)
        self.size_label.pack(anchor="w", pady=(0,3))

        self.uploader_label = ctk.CTkLabel(info_text_frame, text="Yazar: -", font=info_font)
        self.uploader_label.pack(anchor="w", pady=(0,3))

        folder_frame = ctk.CTkFrame(self, width=600, height=50)
        folder_frame.pack(pady=10)
        folder_frame.pack_propagate(False)

        self.folder_label = ctk.CTkLabel(folder_frame, text="Kayıt klasörü seçilmedi", width=480, font=info_font)
        self.folder_label.pack(side="left", padx=10)

        folder_btn = ctk.CTkButton(folder_frame, text="Klasör Seç", width=130, height=35, command=self.select_folder)
        folder_btn.pack(side="left", padx=10)

        self.download_btn = ctk.CTkButton(self, text="MP3 İndir", state="disabled", command=self.start_download)
        self.download_btn.pack(pady=15)

        self.status_label = ctk.CTkLabel(self, text="", font=info_font)
        self.status_label.pack(pady=5)

        # İlerleme çubuğu eklendi
        self.progress_bar = ctk.CTkProgressBar(self, orientation="horizontal", width=600)
        self.progress_bar.set(0)
        self.progress_bar.configure(mode="determinate")
        self.progress_bar.pack(pady=(5, 10))

        self.url_var.trace_add("write", self.on_url_change)

    def on_url_change(self, *args):
        url = self.url_var.get().strip()
        if url == "":
            self.clear_info()
            return
        threading.Thread(target=self.fetch_video_info, args=(url,), daemon=True).start()

    def clear_info(self):
        self.video_info = None
        self.title_label.configure(text="Başlık: -")
        self.duration_label.configure(text="Süre: -")
        self.size_label.configure(text="Boyut: -")
        self.uploader_label.configure(text="Yazar: -")
        self.thumbnail_label.configure(image=None, text="Thumbnail burada gösterilecek")
        self.download_btn.configure(state="disabled")
        self.status_label.configure(text="")
        self.thumb_img = None
        self.progress_bar.set(0)

    def select_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_path = folder_selected
            self.folder_label.configure(text=f"Klasör: {folder_selected}")

    def fetch_video_info(self, url):
        self.after(0, lambda: self.status_label.configure(text="Video bilgisi alınıyor..."))
        ydl_opts = {'quiet': True, 'skip_download': True}
        try:
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                self.video_info = info

                thumb_url = info.get("thumbnail")
                if thumb_url:
                    response = requests.get(thumb_url)
                    response.raise_for_status()
                    img_data = response.content
                    pil_img = Image.open(BytesIO(img_data)).convert("RGBA")
                    pil_img.thumbnail((150, 90))
                    self.thumb_img = CTkImage(light_image=pil_img, dark_image=pil_img, size=(150, 90))
                    self.after(0, lambda: self.thumbnail_label.configure(image=self.thumb_img, text=""))

                def update_ui():
                    title = info.get('title', 'Bilinmiyor')
                    duration_sec = info.get('duration', 0)
                    size_bytes = info.get('filesize_approx') or info.get('filesize') or 0
                    uploader = info.get('uploader', 'Bilinmiyor')

                    self.title_label.configure(text=f"Başlık: {title}")
                    self.duration_label.configure(text=f"Süre: {duration_sec//60} dk {duration_sec%60} sn")
                    self.size_label.configure(text=f"Boyut: {size_bytes/(1024*1024):.2f} MB")
                    self.uploader_label.configure(text=f"Yazar: {uploader}")
                    self.download_btn.configure(state="normal")
                    self.status_label.configure(text="Video bilgisi alındı")

                self.after(0, update_ui)

        except Exception as e:
            self.after(0, lambda: self.status_label.configure(text=f"Hata: {str(e)}"))
            self.after(0, self.clear_info)

    def start_download(self):
        if not self.video_info:
            messagebox.showwarning("Uyarı", "Önce geçerli bir video URL'si girin.")
            return
        if not self.folder_path:
            messagebox.showwarning("Uyarı", "Lütfen kayıt klasörü seçin.")
            return

        self.download_btn.configure(state="disabled")
        self.status_label.configure(text="MP3 indiriliyor...")
        self.progress_bar.set(0)
        self.progress_bar.start()
        threading.Thread(target=self.download_thread, daemon=True).start()

    def download_thread(self):
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.folder_path, '%(title)s.%(ext)s'),
            'quiet': True,
            'noplaylist': True,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.url_var.get()])
            self.after(0, lambda: self.status_label.configure(text="✅ MP3 indirme tamamlandı!"))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Hata", f"İndirme başarısız: {str(e)}"))
            self.after(0, lambda: self.status_label.configure(text="❌ İndirme hatası"))
        finally:
            self.after(0, lambda: self.download_btn.configure(state="normal"))
            self.after(0, lambda: self.progress_bar.stop())
            self.after(0, lambda: self.progress_bar.set(0))

if __name__ == "__main__":
    app = YTDownloaderApp()
    app.mainloop()
