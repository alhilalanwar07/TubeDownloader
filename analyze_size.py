import os

def analyze_build_size():
    print("--- Analisis Ukuran File ---")
    
    dist_file = r'dist\TubeDownloader.exe'
    if os.path.exists(dist_file):
        size_mb = os.path.getsize(dist_file) / (1024 * 1024)
        print(f"Total Ukuran .exe Saat Ini: {size_mb:.2f} MB")
    else:
        print("File .exe tidak ditemukan.")
        return

    bin_path = 'bin'
    ffmpeg_path = os.path.join(bin_path, 'ffmpeg.exe')
    
    if os.path.exists(ffmpeg_path):
        ffmpeg_size = os.path.getsize(ffmpeg_path) / (1024 * 1024)
        print(f" - Komponen FFmpeg (bundled): ~{ffmpeg_size:.2f} MB (sebelum kompresi)")
        print(f"   (FFmpeg dikompresi oleh PyInstaller menjadi sekitar 40-50% dari ukuran aslinya di dalam .exe)")
    
    print(f" - Core Aplikasi (Python + PyQt6): ~{size_mb - (ffmpeg_size * 0.5):.2f} MB (Estimasi)")

    print("\n--- Optimasi yang Telah Diterapkan ---")
    print("1. [Excludes] Menghapus modul PyQt6 yang tidak digunakan (WebEngine, QML, 3D, dll).")
    print("2. [Dependency] Menghapus 'ffprobe.exe' dari bundle (hanya menyertakan 'ffmpeg.exe').")
    print("3. [Strip] Mengaktifkan flag strip (simbol debug dihapus jika tool tersedia).")

    print("\n--- Saran Lanjutan ---")
    print("Jika 77MB masih dianggap terlalu besar:")
    print("-> Opsi Ekstrem: Jangan bundle FFmpeg. Biarkan user download sendiri atau aplikasi download saat runtime.")
    print("   (Ini akan menurunkan ukuran menjadi sekitar 25-30 MB)")

if __name__ == "__main__":
    analyze_build_size()
