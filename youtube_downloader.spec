# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

# yt_dlp 전체 수집 (500+ 사이트 추출기 포함)
yt_datas, yt_binaries, yt_hidden = collect_all('yt_dlp')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=yt_binaries,
    datas=yt_datas,
    hiddenimports=yt_hidden + [
        'PyQt5',
        'PyQt5.QtWidgets',
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.sip',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas'],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='YouTubeDownloader',
    debug=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,      # 콘솔 창 없음 (GUI 전용)
    icon=None,
)
