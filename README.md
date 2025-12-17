# TubeDownloader

Aplikasi YouTube Downloader untuk Windows berbasis Python dan PyQt6.

## Fitur

*   **Pilihan Kualitas:** Mendukung download video hingga resolusi 1080p (atau lebih tinggi jika tersedia).
*   **Konversi Format:** Konversi otomatis ke MP4, MP3 (Audio), atau WEBM.
*   **Antarmuka Modern:** GUI bersih menggunakan PyQt6.
*   **Riwayat Download:** Menyimpan daftar download yang telah selesai dalam sesi.
*   **Portable:** Dapat dikompilasi menjadi satu file `.exe` yang sudah menyertakan FFmpeg.

## Prasyarat

Sebelum menjalankan atau membangun aplikasi, pastikan Anda memiliki:

1.  **Python 3.10+**: [Download Python](https://www.python.org/downloads/)

## Instalasi & Menjalankan (Development)

1.  **Clone atau Download repository ini.**
2.  **Buat Virtual Environment (Opsional tapi disarankan):**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```
3.  **Install Dependensi:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Setup FFmpeg (Otomatis):**
    Jalankan script berikut untuk mendownload FFmpeg yang diperlukan agar aplikasi berjalan lancar:
    ```bash
    python setup_ffmpeg.py
    ```
5.  **Jalankan Aplikasi:**
    ```bash
    python main.py
    ```

## Cara Build (Membuat .exe)

Untuk membuat file executable tunggal (Portable) yang sudah *include* FFmpeg:

1.  Pastikan `pyinstaller` terinstall:
    ```bash
    pip install pyinstaller
    ```
2.  Pastikan Anda sudah menjalankan `python setup_ffmpeg.py` sebelumnya.
3.  Jalankan perintah build menggunakan file spec yang disediakan:
    ```bash
    pyinstaller tubeDownloader.spec
    ```
4.  File `.exe` akan muncul di folder `dist/`.

## Cara Membuat Installer (Setup.exe)

1.  Pastikan Anda telah melakukan langkah "Cara Build" di atas dan memiliki `dist/TubeDownloader.exe`.
2.  Install [Inno Setup](https://jrsoftware.org/isdl.php).
3.  Buka file `setup_script.iss` menggunakan Inno Setup Compiler.
4.  Klik **Build** -> **Compile**.
5.  Installer akan dibuat di folder `dist/installer/`.

## Struktur Proyek

*   `main.py`: Entry point aplikasi.
*   `src/gui.py`: Kode antarmuka pengguna (PyQt6).
*   `src/core.py`: Logika download menggunakan `yt-dlp`.
*   `src/utils.py`: Fungsi bantuan (validasi, formatting).
*   `setup_ffmpeg.py`: Script download FFmpeg otomatis.
*   `tubeDownloader.spec`: Konfigurasi PyInstaller.
*   `setup_script.iss`: Konfigurasi Inno Setup.

## Lisensi

MIT License
