# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for copyright-guard (same spec for macOS and Windows)
#
# Build on macOS:   pyinstaller copyright_guard.spec  → dist/copyright-guard/ (folder with exe + packages)
# Build on Windows: pyinstaller copyright_guard.spec  → dist/copyright-guard/ (folder with .exe + packages)
#
# Onedir build (like legacy movie-antipiracy): packages appear as files in dist, not inside a single exe.

import sys
import os

block_cipher = None

# Config and template files to bundle (dest '.' = root of extracted bundle at runtime)
_config_ini = [
    ('appid.ini', '.'),
    ('whois-location-config.ini', '.'),
    ('iknow-config.ini', '.'),
    ('run-config.ini', '.'),
]
_templates = [('src/templates', 'templates')]
_oauth = []
if os.path.isfile('client_secret.json'):
    _oauth.append(('client_secret.json', '.'))

# macOS: use entitlements to avoid Gatekeeper/installer errors (e.g. com.apple.installer.pagecontroller -1)
_entitlements_file = None
if sys.platform == 'darwin' and os.path.isfile('entitlements-mac.plist'):
    _entitlements_file = 'entitlements-mac.plist'

a = Analysis(
    ['src/__main__.py'],
    pathex=['src'],
    binaries=[],
    datas=_config_ini + _templates + _oauth,
    hiddenimports=[
        'tkinter',
        'ttkthemes',
        'PIL',
        'PIL._tkinter_finder',
        'cv2',
        'flask',
        'jinja2',
        'werkzeug',
        'werkzeug.serving',
        'selenium',
        'selenium.webdriver',
        'selenium.webdriver.chrome.service',
        'selenium.webdriver.chrome.options',
        'selenium.webdriver.common.by',
        'selenium.webdriver.support',
        'selenium.webdriver.support.expected_conditions',
        'openpyxl',
        'openpyxl.styles',
        'openpyxl.utils',
        'supabase',
        'beautifulsoup4',
        'bs4',
        'configparser',
        'google',
        'google.oauth2',
        'google.auth',
        'google_auth_oauthlib',
        'google.cloud.storage',
        'google.cloud.documentai',
        'googleapiclient',
        'client',
        'client.main_app',
        'client.torrent_view',
        'client.torrent_controller',
        'client.torrent_config_controller',
        'client.iknow_view',
        'client.iknow_controller',
        'client.iknow_config_controller',
        'client.whois_location_view',
        'client.whois_location_controller',
        'client.whois_location_config_controller',
        'service.location_flask_web',
        'service.feature_flag_service',
        'service.whois_search',
        'service.adress_search',
        'service.excell_service',
        'service.screenshot_service',
        'service.iknow_service',
        'service.google_cloud_service',
        'service.image_editer',
        'utility.elapsed_time',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['hook-runtime-frozen.py'],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='copyright-guard',
    debug=True,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=_entitlements_file,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='copyright-guard',
)