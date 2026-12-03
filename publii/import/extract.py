import re
from clean import blocks
txt = lambda b: re.sub(r'<[^>]+>', '', b[1]).strip() if len(b) == 2 else ''
GREETING = re.compile(r'^(hi|hey|hello|dear)\b.*beautiful', re.I)
SIGNOFF = re.compile(r'^(xo|xoxo|with love|love),?\s*(<br>)?\s*alana', re.I)
PROMO = re.compile(r'^(mom halo partner spotlight|promo corner|could you be our next|seeking content creators|the kayfetz method|with love,?$)', re.I)

def letter(src):
    bl = blocks(src)
    start = next(i for i, b in enumerate(bl) if GREETING.match(txt(b))) + 1
    for i in range(start, len(bl)):
        if len(bl[i]) == 2 and SIGNOFF.match(re.sub(r'<(?!br)[^>]+>', '', bl[i][1]).strip()):
            return bl[start:i + 1]
        if PROMO.match(txt(bl[i])):
            return bl[start:i]
    raise ValueError('no end found')
