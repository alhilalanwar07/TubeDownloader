import os
import zipfile
import shutil
import requests
import sys

FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
BIN_DIR = os.path.join(os.path.dirname(__file__), 'bin')

def setup_ffmpeg():
    if not os.path.exists(BIN_DIR):
        os.makedirs(BIN_DIR)

    ffmpeg_exe = os.path.join(BIN_DIR, 'ffmpeg.exe')
    ffprobe_exe = os.path.join(BIN_DIR, 'ffprobe.exe')

    if os.path.exists(ffmpeg_exe) and os.path.exists(ffprobe_exe):
        print("FFmpeg already exists in ./bin")
        return

    print(f"Downloading FFmpeg from {FFMPEG_URL}...")
    zip_path = "ffmpeg.zip"
    
    try:
        with requests.get(FFMPEG_URL, stream=True) as r:
            r.raise_for_status()
            total_length = r.headers.get('content-length')
            
            with open(zip_path, 'wb') as f:
                if total_length is None: # no content length header
                    f.write(r.content)
                else:
                    dl = 0
                    total_length = int(total_length)
                    for data in r.iter_content(chunk_size=4096):
                        dl += len(data)
                        f.write(data)
                        done = int(50 * dl / total_length)
                        sys.stdout.write(f"\r[{'=' * done}{' ' * (50-done)}] {dl/1024/1024:.2f} MB")
                        sys.stdout.flush()
        
        print("\nDownload complete. Extracting...")

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # The zip usually contains a subfolder like "ffmpeg-6.0-essentials_build/bin/ffmpeg.exe"
            # We need to find where the exe files are
            for file in zip_ref.namelist():
                if file.endswith("bin/ffmpeg.exe"):
                    source = zip_ref.open(file)
                    target = open(ffmpeg_exe, "wb")
                    with source, target:
                        shutil.copyfileobj(source, target)
                    print(f"Extracted ffmpeg.exe")
                elif file.endswith("bin/ffprobe.exe"):
                    source = zip_ref.open(file)
                    target = open(ffprobe_exe, "wb")
                    with source, target:
                        shutil.copyfileobj(source, target)
                    print(f"Extracted ffprobe.exe")

        print("FFmpeg setup complete.")
    
    except Exception as e:
        print(f"\nError setting up FFmpeg: {e}")
    finally:
        if os.path.exists(zip_path):
            try:
                os.remove(zip_path)
            except:
                pass

if __name__ == "__main__":
    setup_ffmpeg()
