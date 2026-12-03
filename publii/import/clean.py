# Kit email HTML -> list of clean blog blocks (html strings).
import html, re
from html.parser import HTMLParser

BLOCK = {'p', 'h1', 'h2', 'h3', 'h4', 'li', 'blockquote'}
INLINE = {'strong': 'strong', 'b': 'strong', 'em': 'em', 'i': 'em', 'u': None, 'span': None}
ZW = re.compile('[​‌‍﻿]')

class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.blocks, s.cur, s.tag, s.skip, s.list = [], None, None, 0, None
        s.link = None
    def flush(s):
        if s.cur is not None:
            txt = ''.join(s.cur).strip()
            txt = re.sub(r'(<br>\s*)+$', '', re.sub(r'^(\s*<br>)+', '', txt)).strip()
            if re.sub(r'<[^>]+>|\s|&nbsp;', '', txt):
                s.blocks.append((s.tag, txt))
        s.cur = s.tag = None
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ('style', 'script', 'head', 'title'):
            s.skip += 1; return
        if s.skip: return
        if t in BLOCK:
            s.flush(); s.cur, s.tag = [], t
        elif t == 'br' and s.cur is not None:
            s.cur.append('<br>')
        elif t == 'img' and a.get('src'):
            s.flush(); s.blocks.append(('img', a['src'], s.link))
        elif t == 'a':
            href = a.get('href', '')
            s.link = href
            if 'email-button' in (a.get('class') or ''):
                s.flush(); s.cur, s.tag = [], 'button'; s.btn = href
            elif s.cur is not None:
                s.cur.append(f'<a href="{html.escape(href)}">')
        elif t in INLINE and INLINE[t] and s.cur is not None:
            s.cur.append(f'<{INLINE[t]}>')
    def handle_endtag(s, t):
        if t in ('style', 'script', 'head', 'title'):
            s.skip -= 1; return
        if s.skip: return
        if t in BLOCK and s.tag == t:
            s.flush()
        elif t == 'a':
            if s.tag == 'button':
                txt = ''.join(s.cur).strip(); s.cur = None; s.tag = None
                if txt: s.blocks.append(('button', txt, s.btn))
            elif s.cur is not None:
                s.cur.append('</a>')
            s.link = None
        elif t in INLINE and INLINE[t] and s.cur is not None:
            s.cur.append(f'</{INLINE[t]}>')
    def handle_data(s, d):
        if s.skip or s.cur is None: return
        s.cur.append(html.escape(ZW.sub('', d).replace('\xa0', ' '), quote=False))
    def handle_comment(s, d):
        pass  # drops <!--[if mso]> duplicate buttons

def blocks(src):
    src = re.sub(r'<!--\[if mso\]>.*?<!\[endif\]-->', '', src, flags=re.S)
    p = P(); p.feed(src); p.flush()
    out = []
    for b in p.blocks:
        if b[0] in BLOCK:
            t = re.sub(r'<(strong|em)>\s*</\1>', '', b[1])
            t = re.sub(r'\s{2,}', ' ', t)
            out.append((b[0], t.strip()))
        else:
            out.append(b)
    return out
