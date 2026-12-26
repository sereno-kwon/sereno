#!/usr/bin/env python3
"""Build every generated part of the site, in the order they depend on each other.

Usage: python3 scripts/build_all.py
"""
import subprocess, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
for name in ('build_writing.py', 'build_diary.py', 'build_mobility.py',
             'build_map.py', 'build_index.py', 'build_sitemap.py'):
    f = HERE / name
    if f.exists():
        subprocess.run([sys.executable, str(f)], check=True)
