#!/usr/bin/env python3
"""Build Moto Diary at /diary/. The work is in scripts/build_section.py, which the
Writing section shares; this wrapper only names the section.

Sources come from the Notion "Moto Diary" database (Machine 페이지), the same way
Writing does: 상태가 "발행"인 글만 diary/src/ 로 내려오고 여기서 페이지가 됩니다.

Usage: python3 scripts/build_diary.py
"""
from build_section import build

if __name__ == '__main__':
    build('diary')
