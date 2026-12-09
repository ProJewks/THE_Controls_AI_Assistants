"""Pre-import length check for generated L5X files (Studio 5000 V37).

Studio 5000 crashes (RxE_AF_CPP_EXCEPTION_PRIMARY_THREAD) or rejects the import when text fields are too long.
Known evidence: a Description over ~255 chars fails with an error; an AOI RevisionNote of 1300 chars crashed the
import (938 imported fine; 1971 crashed later). The largest rung comment known to import is 1149 (1208 was a
suspect). The limits below are deliberately conservative.

Usage: python l5x_limit_check.py file1.L5X [file2.L5X ...]   (exit code 1 if anything is over)

The MCP server's validate_l5x_changes tool applies the same limits (src/l5x_analyzer/l5x_validate.py,
TEXT_LIMITS). Keep the two in step.
"""
import re
import sys

LIMITS = [
    # (label, regex capturing the text, max chars)
    ('RevisionNote', r'<RevisionNote>\s*<!\[CDATA\[(.*?)\]\]>', 600),
    ('Description', r'<Description>\s*<!\[CDATA\[(.*?)\]\]>', 230),
    ('Rung/line Comment', r'<Comment>\s*<!\[CDATA\[(.*?)\]\]>', 1150),
    ('Tag operand Comment', r'<Comment Operand="[^"]*">\s*<!\[CDATA\[(.*?)\]\]>', 230),
    ('Text in Line (ST line)', r'<Line Number="\d+">\s*<!\[CDATA\[(.*?)\]\]>', 1150),
]


def check(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    bad = 0
    for label, rx, mx in LIMITS:
        for m in re.finditer(rx, t, re.S):
            n = len(m.group(1))
            if n > mx:
                line = t.count('\n', 0, m.start()) + 1
                print('%s:%d  %s is %d chars (limit %d): %s...' % (path, line, label, n, mx, m.group(1)[:60].replace('\n', ' ')))
                bad += 1
    return bad


if __name__ == '__main__':
    total = sum(check(p) for p in sys.argv[1:])
    print('OVER LIMIT: %d' % total if total else 'all within limits')
    sys.exit(1 if total else 0)
