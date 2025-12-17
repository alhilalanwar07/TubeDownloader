import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QComboBox, QProgressBar,
    QTabWidget, QListWidget, QMessageBox, QFileDialog, QGroupBox,
    QFormLayout, QDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QIcon, QPixmap, QAction
import requests

from src.core import DownloadWorker, get_video_info, get_ffmpeg_location
from src.utils import validate_youtube_url, get_default_download_path
from src.ffmpeg_installer import FFmpegInstallerThread

class FFmpegInstallDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Setting up FFmpeg")
        self.setFixedSize(400, 150)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Downloading additional components (FFmpeg)...\nThis is required for the application to work correctly."))
        
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Initializing...")
        layout.addWidget(self.status_label)
        
        self.thread = FFmpegInstallerThread()
        self.thread.progress_signal.connect(self.update_progress)
        self.thread.finished_signal.connect(self.on_finished)
        self.thread.start()

    def update_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)

    def on_finished(self, success, message):
        if success:
            self.accept()
        else:
            QMessageBox.critical(self, "Setup Failed", f"Failed to setup FFmpeg: {message}")
            self.reject()

class DownloadThread(QThread):
    progress_signal = pyqtSignal(float, str, str) # percent, speed, eta
    finished_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)

    def __init__(self, url, options):
        super().__init__()
        self.url = url
        self.options = options
        self.worker = None

    def run(self):
        self.worker = DownloadWorker(
            self.url,
            self.options,
            self.update_progress,
            self.download_finished,
            self.download_error
        )
        self.worker.run()

    def update_progress(self, percent, speed, eta):
        self.progress_signal.emit(percent, speed, eta)

    def download_finished(self, url):
        self.finished_signal.emit(url)

    def download_error(self, error):
        self.error_signal.emit(error)

    def cancel(self):
        if self.worker:
            self.worker.cancel()

class InfoThread(QThread):
    info_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            info = get_video_info(self.url)
            self.info_signal.emit(info)
        except Exception as e:
            self.error_signal.emit(str(e))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TubeDownloader - YouTube Downloader")
        self.setGeometry(100, 100, 800, 600)
        
        self.download_path = get_default_download_path()
        self.current_video_info = None
        self.active_threads = []

        self.init_ui()
        
        # Check for FFmpeg after UI is initialized
        self.check_ffmpeg()

    def check_ffmpeg(self):
        if not get_ffmpeg_location():
            reply = QMessageBox.question(
                self, 
                "Missing Component", 
                "FFmpeg is missing. It is required for high quality downloads.\nDo you want to download it now? (~30MB)",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                dialog = FFmpegInstallDialog(self)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    QMessageBox.information(self, "Success", "FFmpeg setup complete!")
                else:
                    QMessageBox.warning(self, "Warning", "FFmpeg setup failed or was cancelled. Some features may not work.")
            else:
                QMessageBox.warning(self, "Warning", "You chose not to install FFmpeg. Video quality and format conversion may be limited.")

    def init_ui(self):
        # Menu Bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu('File')
        
        exit_action = QAction('Exit', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menubar.addMenu('Help')
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Downloader Tab
        self.downloader_tab = QWidget()
        self.setup_downloader_tab()
        self.tabs.addTab(self.downloader_tab, "Downloader")

        # History Tab
        self.history_tab = QWidget()
        self.setup_history_tab()
        self.tabs.addTab(self.history_tab, "History")

    def setup_downloader_tab(self):
        layout = QVBoxLayout(self.downloader_tab)

        # URL Input Section
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste YouTube URL here...")
        self.url_input.textChanged.connect(self.reset_info)
        url_layout.addWidget(self.url_input)

        self.fetch_btn = QPushButton("Fetch Info")
        self.fetch_btn.clicked.connect(self.fetch_video_info)
        url_layout.addWidget(self.fetch_btn)
        layout.addLayout(url_layout)

        # Video Info Section (Initially Hidden or Empty)
        self.info_group = QGroupBox("Video Information")
        info_layout = QHBoxLayout()
        
        self.thumbnail_label = QLabel("No Video Selected")
        self.thumbnail_label.setFixedSize(320, 180)
        self.thumbnail_label.setStyleSheet("border: 1px solid gray; background-color: #f0f0f0;")
        self.thumbnail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(self.thumbnail_label)

        details_layout = QFormLayout()
        self.title_label = QLabel("-")
        self.title_label.setWordWrap(True)
        self.uploader_label = QLabel("-")
        self.duration_label = QLabel("-")
        
        details_layout.addRow("Title:", self.title_label)
        details_layout.addRow("Channel:", self.uploader_label)
        details_layout.addRow("Duration:", self.duration_label)
        
        info_layout.addLayout(details_layout)
        self.info_group.setLayout(info_layout)
        layout.addWidget(self.info_group)

        # Settings Section
        settings_layout = QHBoxLayout()
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP4 (Video)", "MP3 (Audio Only)", "WEBM (Video)"])
        settings_layout.addWidget(QLabel("Format:"))
        settings_layout.addWidget(self.format_combo)

        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Best Available", "1080p", "720p", "360p"])
        settings_layout.addWidget(QLabel("Quality:"))
        settings_layout.addWidget(self.quality_combo)

        self.path_btn = QPushButton(f"Path: {os.path.basename(self.download_path)}")
        self.path_btn.clicked.connect(self.change_download_path)
        settings_layout.addWidget(self.path_btn)

        layout.addLayout(settings_layout)

        # Download Actions
        action_layout = QHBoxLayout()
        self.download_btn = QPushButton("Download")
        self.download_btn.clicked.connect(self.start_download)
        self.download_btn.setEnabled(False)
        self.download_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        action_layout.addWidget(self.download_btn)
        layout.addLayout(action_layout)

        # Progress Section
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        layout.addStretch()

    def setup_history_tab(self):
        layout = QVBoxLayout(self.history_tab)
        self.history_list = QListWidget()
        layout.addWidget(self.history_list)
        
        clear_btn = QPushButton("Clear History")
        clear_btn.clicked.connect(self.history_list.clear)
        layout.addWidget(clear_btn)

    def change_download_path(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Download Directory", self.download_path)
        if folder:
            self.download_path = folder
            self.path_btn.setText(f"Path: {os.path.basename(folder)}")

    def reset_info(self):
        self.download_btn.setEnabled(False)
        self.status_label.setText("Ready")
        self.progress_bar.setValue(0)

    def fetch_video_info(self):
        url = self.url_input.text().strip()
        if not validate_youtube_url(url):
            QMessageBox.warning(self, "Invalid URL", "Please enter a valid YouTube URL.")
            return

        self.status_label.setText("Fetching video info...")
        self.fetch_btn.setEnabled(False)
        
        self.info_thread = InfoThread(url)
        self.info_thread.info_signal.connect(self.on_info_received)
        self.info_thread.error_signal.connect(self.on_info_error)
        self.info_thread.start()

    def on_info_received(self, info):
        self.current_video_info = info
        self.title_label.setText(info['title'])
        self.uploader_label.setText(info['uploader'])
        self.duration_label.setText(str(info['duration']) + "s") # Simple format for now
        
        # Load thumbnail (async approach simplified for this example by using requests in UI thread - usually bad but ok for small image)
        try:
            if info['thumbnail']:
                data = requests.get(info['thumbnail']).content
                pixmap = QPixmap()
                pixmap.loadFromData(data)
                self.thumbnail_label.setPixmap(pixmap.scaled(320, 180, Qt.AspectRatioMode.KeepAspectRatio))
        except:
            self.thumbnail_label.setText("Thumbnail Error")

        self.fetch_btn.setEnabled(True)
        self.download_btn.setEnabled(True)
        self.status_label.setText("Video found ready to download.")

    def on_info_error(self, error):
        self.fetch_btn.setEnabled(True)
        self.status_label.setText(f"Error: {error}")
        QMessageBox.critical(self, "Error", f"Could not fetch info: {error}")

    def start_download(self):
        if not self.current_video_info:
            return

        url = self.url_input.text().strip()
        fmt_index = self.format_combo.currentIndex()
        qual_index = self.quality_combo.currentIndex()

        # Build yt-dlp options
        ydl_opts = {
            'paths': {'home': self.download_path},
            'noplaylist': True,
        }

        # Format Selection logic
        if fmt_index == 1: # MP3
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        else: # Video
            # Simplified quality selection
            if qual_index == 0: # Best
                ydl_opts['format'] = 'bestvideo+bestaudio/best'
            elif qual_index == 1: # 1080p
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]'
            elif qual_index == 2: # 720p
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]'
            elif qual_index == 3: # 360p
                ydl_opts['format'] = 'bestvideo[height<=360]+bestaudio/best[height<=360]'
            
            if fmt_index == 0: # MP4
                ydl_opts['merge_output_format'] = 'mp4'
            elif fmt_index == 2: # WEBM
                ydl_opts['merge_output_format'] = 'webm'

        self.download_thread = DownloadThread(url, ydl_opts)
        self.download_thread.progress_signal.connect(self.on_download_progress)
        self.download_thread.finished_signal.connect(self.on_download_finished)
        self.download_thread.error_signal.connect(self.on_download_error)
        
        self.download_btn.setEnabled(False)
        self.status_label.setText("Starting download...")
        
        self.download_thread.start()

    def on_download_progress(self, percent, speed, eta):
        self.progress_bar.setValue(int(percent))
        self.status_label.setText(f"Downloading: {percent}% | Speed: {speed} | ETA: {eta}")

    def on_download_finished(self, url):
        self.status_label.setText("Download Complete!")
        self.download_btn.setEnabled(True)
        self.progress_bar.setValue(100)
        self.history_list.addItem(f"[Done] {self.current_video_info.get('title', url)}")
        QMessageBox.information(self, "Success", "Download completed successfully!")

    def on_download_error(self, error):
        self.status_label.setText("Error occurred")
        self.download_btn.setEnabled(True)
        QMessageBox.critical(self, "Download Error", error)

    def show_about(self):
        QMessageBox.about(self, "About TubeDownloader", 
                          "TubeDownloader v1.0\n\nBuilt with Python & PyQt6.\nPowered by yt-dlp.")
