import os
import sys
import shutil
import zipfile
import requests
from PyQt6.QtCore import QThread, pyqtSignal

FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class FFmpegInstallerThread(QThread):
    progress_signal = pyqtSignal(int, str) # percent, status message
    finished_signal = pyqtSignal(bool, str) # success, message

    def run(self):
        base_path = get_base_path()
        bin_dir = os.path.join(base_path, 'bin')
        zip_path = os.path.join(base_path, "ffmpeg.zip")

        if not os.path.exists(bin_dir):
            try:
                os.makedirs(bin_dir)
            except Exception as e:
                self.finished_signal.emit(False, f"Failed to create bin directory: {e}")
                return

        ffmpeg_exe = os.path.join(bin_dir, 'ffmpeg.exe')
        ffprobe_exe = os.path.join(bin_dir, 'ffprobe.exe')

        if os.path.exists(ffmpeg_exe):
            self.finished_signal.emit(True, "FFmpeg already exists.")
            return

        try:
            self.progress_signal.emit(0, "Connecting to server...")
            with requests.get(FFMPEG_URL, stream=True) as r:
                r.raise_for_status()
                total_length = r.headers.get('content-length')
                
                with open(zip_path, 'wb') as f:
                    if total_length is None:
                        f.write(r.content)
                        self.progress_signal.emit(50, "Downloading...")
                    else:
                        dl = 0
                        total_length = int(total_length)
                        for data in r.iter_content(chunk_size=4096):
                            dl += len(data)
                            f.write(data)
                            percent = int(100 * dl / total_length)
                            self.progress_signal.emit(percent, f"Downloading: {percent}%")
            
            self.progress_signal.emit(100, "Extracting...")
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                for file in zip_ref.namelist():
                    if file.endswith("bin/ffmpeg.exe"):
                        source = zip_ref.open(file)
                        target = open(ffmpeg_exe, "wb")
                        with source, target:
                            shutil.copyfileobj(source, target)
                    # We can skip ffprobe to save space if needed, 
                    # but since user is downloading it fresh, might as well keep it?
                    # Let's keep ffmpeg only as per requirement optimization.
                    # elif file.endswith("bin/ffprobe.exe"):
                    #     source = zip_ref.open(file)
                    #     target = open(ffprobe_exe, "wb")
                    #     with source, target:
                    #         shutil.copyfileobj(source, target)

            self.finished_signal.emit(True, "Installation complete.")
        
        except Exception as e:
            self.finished_signal.emit(False, str(e))
        finally:
            if os.path.exists(zip_path):
                try:
                    os.remove(zip_path)
                except:
                    pass
