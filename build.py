#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Build PeaceWalkerLocalizationTool.exe with PyInstaller.

    pip install pyinstaller numpy pillow lz4
    python build.py

Produces `dist\PeaceWalkerLocalizationTool.exe` - one file, no console window.
Sources live in `src/`; this script only needs to be told where they are.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
NAME = 'PeaceWalkerLocalizationTool'

# every module the GUI reaches only through a deferred `import` inside a job
HIDDEN = ['olang', 'pdt', 'pdt_pack', 'pdt_unpack', 'pwcrypt', 'pwfont',
          'pwfont_unpack', 'pwpaths', 'pwtex', 'qar', 'txp_unpack', 'txp_pack',
          'slotdat', 'slotitem', 'slottext',
          'pwbc', 'pwfontatlas', 'pwfonts', 'pwxpr',
          'numpy', 'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont',
          'lz4', 'lz4.block']


def main():
    for d in ('build', 'dist'):
        shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)
    cmd = [sys.executable, '-m', 'PyInstaller',
           '--noconfirm', '--clean', '--onefile', '--windowed',
           '--name', NAME,
           '--paths', SRC,
           '--exclude-module', 'tkinter.test',
           '--exclude-module', 'matplotlib',
           '--exclude-module', 'scipy',
           '--exclude-module', 'pytest']
    for m in HIDDEN:
        cmd += ['--hidden-import', m]
    icon = os.path.join(HERE, 'icon.ico')
    if os.path.isfile(icon):
        # --icon gives the .exe its shell icon; --add-data ships the file
        # itself so the window can set its own icon at runtime.
        cmd += ['--icon', icon, '--add-data', icon + os.pathsep + '.']
    cmd.append(os.path.join(SRC, 'pw_studio.py'))
    print(' '.join(cmd))
    r = subprocess.call(cmd, cwd=HERE)
    if r:
        sys.exit(r)
    exe = os.path.join(HERE, 'dist', NAME + '.exe')
    print('\n%s  %.1f MB' % (exe, os.path.getsize(exe) / 1e6))


if __name__ == '__main__':
    main()
