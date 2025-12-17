import os
import sys
import yt_dlp
import threading

def get_ffmpeg_location():
    """
    Locate FFmpeg binary.
    Prioritizes local 'bin' folder next to the executable/script.
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        base_path = os.path.dirname(sys.executable)
    else:
        # Running from source (src/core.py is in src/)
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Check explicitly in bin folder
    bin_path = os.path.join(base_path, 'bin')
    ffmpeg_exe = os.path.join(bin_path, 'ffmpeg.exe')
    
    if os.path.exists(ffmpeg_exe):
        return bin_path
        
    # Also check base path directly (optional)
    if os.path.exists(os.path.join(base_path, 'ffmpeg.exe')):
        return base_path
        
    return None

class DownloadWorker:
    def __init__(self, url, options, progress_hook, complete_hook, error_hook):
        self.url = url
        self.options = options
        self.progress_hook = progress_hook
        self.complete_hook = complete_hook
        self.error_hook = error_hook
        self.is_cancelled = False

    def run(self):
        # Inject the progress hook into options
        ydl_opts = self.options.copy()
        ydl_opts['progress_hooks'] = [self.my_hook]
        
        # Configure FFmpeg location if available
        ffmpeg_loc = get_ffmpeg_location()
        if ffmpeg_loc:
            ydl_opts['ffmpeg_location'] = ffmpeg_loc
        
        # Ensure output template handles filenames correctly
        if 'outtmpl' not in ydl_opts:
            ydl_opts['outtmpl'] = '%(title)s.%(ext)s'

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.url])
            
            if not self.is_cancelled:
                self.complete_hook(self.url)
        except Exception as e:
            if not self.is_cancelled:
                self.error_hook(str(e))

    def my_hook(self, d):
        if self.is_cancelled:
            raise Exception("Download cancelled by user")
        
        if d['status'] == 'downloading':
            try:
                p = d.get('_percent_str', '0%').replace('%','')
                progress = float(p)
                speed = d.get('_speed_str', 'N/A')
                eta = d.get('_eta_str', 'N/A')
                self.progress_hook(progress, speed, eta)
            except:
                pass # Fail silently on parsing errors
        elif d['status'] == 'finished':
            self.progress_hook(100, "Done", "0s")

    def cancel(self):
        self.is_cancelled = True

def get_video_info(url):
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title', 'Unknown Title'),
                'thumbnail': info.get('thumbnail', ''),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', 'Unknown'),
                'formats': info.get('formats', []) # Could process this for specific availability
            }
    except Exception as e:
        raise Exception(f"Failed to fetch info: {str(e)}")
