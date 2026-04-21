"""
fix_script.py - replaces all unicode curly quotes with ASCII apostrophe/dash equivalents
and then validates the Python script by compiling it.
"""
import re

src_path = 'docs/generate_report.py'

with open(src_path, 'r', encoding='utf-8') as f:
    src = f.read()

# Replace smart quotes with plain quotes
src = src.replace('\u2018', "'")
src = src.replace('\u2019', "'")
src = src.replace('\u201c', "'")   # replace curly-left dquote with single
src = src.replace('\u201d', "'")   # replace curly-right dquote with single
src = src.replace('\u2014', '--')  # em dash
src = src.replace('\u2013', '-')   # en dash
src = src.replace('\u2026', '...')
src = src.replace('\u00e9', 'e')

with open(src_path, 'w', encoding='utf-8') as f:
    f.write(src)

# Validate
import py_compile, sys
try:
    py_compile.compile(src_path, doraise=True)
    print("OK: script compiles cleanly.")
except py_compile.PyCompileError as e:
    print(f"STILL BAD: {e}")
    sys.exit(1)
