# Panduan Upload ke GitHub dan Membuat Release

Panduan ini akan membantu Anda mengupload source code ke GitHub dan merilis file aplikasi (.exe) agar bisa didownload orang lain.

## Bagian 1: Persiapan Repository Lokal

1.  **Inisialisasi Git** (jika belum):
    Buka terminal di folder proyek (`C:\laragon\www\tubeDownloader`) dan jalankan:
    ```bash
    git init
    ```

2.  **Cek .gitignore**:
    Pastikan file `.gitignore` sudah ada (sudah saya buatkan). Ini penting agar file sampah (seperti folder `dist`, `build`, `venv`) tidak ikut terupload.

3.  **Simpan Perubahan (Commit):**
    Jalankan perintah berikut satu per satu:
    ```bash
    git add .
    git commit -m "Update: Optimized executable size and added auto-downloader for FFmpeg"
    ```

## Bagian 2: Membuat Repository di GitHub

1.  Buka [GitHub.com](https://github.com) dan login.
2.  Klik tombol **+** di pojok kanan atas -> **New repository**.
3.  Isi nama repository, misalnya `TubeDownloader`.
4.  Pilih **Public**.
5.  Jangan centang "Initialize with README" (karena kita sudah punya file lokal).
6.  Klik **Create repository**.

## Bagian 3: Upload Code ke GitHub

Setelah repository jadi, GitHub akan menampilkan halaman instruksi. Cari bagian **"…or push an existing repository from the command line"**.

Salin dan jalankan perintah yang mirip dengan ini (ganti `USERNAME` dengan username GitHub Anda):

```bash
git branch -M main
git remote add origin https://github.com/USERNAME/TubeDownloader.git
git push -u origin main
```

*(Jika diminta login, masukkan username dan Personal Access Token / Password GitHub Anda)*

## Bagian 4: Membuat Release (Upload .exe)

Ini adalah langkah agar orang lain bisa mendownload aplikasi Anda tanpa harus install Python.

1.  Pastikan Anda sudah membuild aplikasi menjadi `.exe` (sudah kita lakukan, file ada di folder `dist/TubeDownloader.exe`).
2.  Buka halaman repository Anda di GitHub.
3.  Di sidebar kanan, cari bagian **Releases** dan klik **Create a new release**.
4.  **Choose a tag**: Ketik `v1.1.0` lalu klik "Create new tag".
5.  **Release title**: Isi dengan `TubeDownloader v1.1 - Lite Version`.
6.  **Describe this release**: Tulis catatan rilis, contohnya:
    ```markdown
    Rilis v1.1 (Optimized Size)
    
    Fitur:
    - Ukuran file jauh lebih kecil (~43MB)
    - Auto-download komponen FFmpeg saat pertama kali dijalankan
    - Perbaikan bug dan peningkatan stabilitas
    
    Cara Install:
    1. Download TubeDownloader.exe
    2. Jalankan aplikasi
    3. Jika diminta, klik Yes untuk mendownload komponen tambahan (FFmpeg)
    ```
7.  **Attach binaries**:
    *   Klik kotak "Attach binaries by dropping them here or selecting them".
    *   Upload file `dist/TubeDownloader.exe`.
8.  Klik **Publish release**.

Selesai! Sekarang orang lain bisa mendownload aplikasi Anda melalui link Release tersebut.
