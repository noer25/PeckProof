# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('dict', 'dict'), ('resources', 'resources'), ('PeckProof.ico', '.')]
binaries = []
hiddenimports = ['peckproof', 'peckproof.core', 'peckproof.core.config', 'peckproof.core.dictionary', 'peckproof.core.offline_checker', 'peckproof.core.ai_checker', 'peckproof.core.checker', 'peckproof.core.app_controller', 'peckproof.ui', 'peckproof.ui.main_window', 'peckproof.ui.settings_dialog', 'peckproof.ui.progress_dialog', 'peckproof.utils', 'peckproof.utils.encryption', 'peckproof.utils.report', 'peckproof.resources', 'peckproof.resources.default_dict']
tmp_ret = collect_all('certifi')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PeckProof',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['PeckProof.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='PeckProof',
)
