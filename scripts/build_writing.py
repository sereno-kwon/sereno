#!/usr/bin/env python3
"""Build the Writing section at /writing/. The work is in scripts/build_section.py,
which Moto Diary shares; this wrapper only names the section.

Usage: python3 scripts/build_writing.py
"""
from build_section import build

if __name__ == '__main__':
    build('writing')
