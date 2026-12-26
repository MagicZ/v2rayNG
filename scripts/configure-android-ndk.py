#!/usr/bin/env python3
"""Pin the NDK inside the Android DSL without relying on source line numbers."""

import re
import sys
from pathlib import Path


def configure(source, version):
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Expected a numeric Android NDK version')
    blocks = list(re.finditer(r'(?m)^android[ \t]*\{[ \t]*(?://[^\n]*)?$', source))
    if len(blocks) != 1:
        raise ValueError('Expected exactly one top-level android block')
    start = blocks[0].end()
    closing = re.search(r'(?m)^\}[ \t]*(?://[^\n]*)?$', source[start:])
    if closing is None:
        raise ValueError('Could not locate the end of the android block')
    end = start + closing.start()
    assignments = list(re.finditer(r'(?m)^[ \t]+ndkVersion[ \t]*=[^\n]*$', source))
    if len(assignments) > 1 or any(not start <= m.start() < end for m in assignments):
        raise ValueError('Ambiguous ndkVersion assignment; refusing to rewrite the file')
    setting = f'    ndkVersion = "{version}"'
    if assignments:
        existing = assignments[0]
        return source[:existing.start()] + setting + source[existing.end():]
    return source[:start] + '\n' + setting + source[start:]


if __name__ == '__main__':
    path = Path(sys.argv[1])
    result = configure(path.read_text(encoding='utf-8'), sys.argv[2])
    path.write_text(result, encoding='utf-8')
    print(f'Configured Android NDK {sys.argv[2]} inside android {{ ... }}')
