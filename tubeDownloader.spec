# -*- mode: python ; coding: utf-8 -*-
import os

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[], # Removed FFmpeg bundling
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 
        'Qt6WebEngine', 'Qt6WebEngineCore', 'Qt6WebEngineWidgets',
        'Qt6Qml', 'Qt6Quick', 'Qt6Quick3D', 'Qt6QuickWidgets',
        'Qt6Sql', 'Qt6Multimedia', 'Qt6MultimediaWidgets',
        'Qt6NetworkAuth', 'Qt6Nfc', 'Qt6Pdf', 'Qt6PdfWidgets',
        'Qt6Positioning', 'Qt6RemoteObjects', 'Qt6Sensors',
        'Qt6SerialPort', 'Qt6SpatialAudio', 'Qt6TextToSpeech',
        'Qt6WebChannel', 'Qt6WebSockets', 'Qt6Bluetooth',
        'unittest', 'pydoc', 'xmlrpc'
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='TubeDownloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
