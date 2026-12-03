# Kit broadcasts JSON -> WordPress WXR file for Publii's WordPress importer.
# Usage: python3 -I build_wxr.py <kit_broadcasts.json> <import.csv> <out.xml>
import csv, html, json, re, sys, urllib.request
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape
sys.path.insert(0, __import__('os').path.dirname(__file__))
from extract import letter

src, csv_path, out = sys.argv[1:4]
wanted = {r['subject'].strip() for r in csv.DictReader(open(csv_path, encoding='utf-8-sig')) if r['public'] == 'true'}
posts = [b for b in json.load(open(src)) if b['subject'].strip() in wanted and b['public']]
assert len(posts) == len(wanted), f'matched {len(posts)} of {len(wanted)} CSV rows'

EXT = {'image/jpeg': '.jpg', 'image/png': '.png', 'image/gif': '.gif', 'image/webp': '.webp'}
def with_ext(url):
    # Publii names imported files after the URL's last segment; Kit URLs have no extension.
    req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'blog-import-script'})
    ctype = urllib.request.urlopen(req, timeout=20).headers.get_content_type()
    return url + EXT[ctype]  # KeyError on a non-image is deliberate: better than a broken import

def render(blocks):
    out, in_list, images = [], False, []
    for b in blocks:
        if b[0] == 'li' and not in_list: out.append('<ul>'); in_list = True
        if b[0] != 'li' and in_list: out.append('</ul>'); in_list = False
        if b[0] == 'img':
            url = with_ext(b[1]); images.append(url)
            img = f'<img src="{html.escape(url)}" alt="">'
            out.append(f'<figure>{f"<a href={chr(34)}{html.escape(b[2])}{chr(34)}>{img}</a>" if b[2] and b[2].startswith("http") else img}</figure>')
        elif b[0] == 'button':
            out.append(f'<p><a href="{html.escape(b[2])}">{b[1]}</a></p>')
        else:
            out.append(f'<{b[0]}>{b[1]}</{b[0]}>')
    if in_list: out.append('</ul>')
    return '\n'.join(out), images

cdata = lambda s: '<![CDATA[' + s.replace(']]>', ']]]]><![CDATA[>') + ']]>'
items = []
for i, b in enumerate(sorted(posts, key=lambda b: b['published_at']), start=1):
    body, images = render(letter(b['content']))
    dt = datetime.fromisoformat(b['published_at'].replace('Z', '+00:00')).astimezone(timezone.utc)
    slug = b['public_url'].rstrip('/').rsplit('/', 1)[-1]
    first_p = re.sub(r'<[^>]+>', '', next((m for m in re.findall(r'<p>(.*?)</p>', body)), ''))
    excerpt = first_p if len(first_p) <= 200 else first_p[:197].rsplit(' ', 1)[0] + '…'
    items.append(f'''<item>
<title>{escape(b['subject'].strip())}</title>
<pubDate>{format_datetime(dt)}</pubDate>
<dc:creator>alana</dc:creator>
<guid isPermaLink="false">kit-broadcast-{b['id']}</guid>
<content:encoded>{cdata(body)}</content:encoded>
<excerpt:encoded>{cdata(excerpt)}</excerpt:encoded>
<wp:post_id>{i}</wp:post_id>
<wp:post_date>{dt:%Y-%m-%d %H:%M:%S}</wp:post_date>
<wp:post_date_gmt>{dt:%Y-%m-%d %H:%M:%S}</wp:post_date_gmt>
<wp:post_name>{slug}</wp:post_name>
<wp:status>publish</wp:status>
<wp:post_type>post</wp:post_type>
</item>''')
    print(f'{dt:%Y-%m-%d}  {slug}  ({len(images)} images)')  # no cover set: pick one per post in Publii

open(out, 'w').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
<title>Alana Kayfetz</title>
<link>https://blog.alanakayfetz.com</link>
<language>en-CA</language>
<wp:wxr_version>1.2</wp:wxr_version>
<wp:base_site_url>https://blog.alanakayfetz.com</wp:base_site_url>
<wp:base_blog_url>https://blog.alanakayfetz.com</wp:base_blog_url>
<wp:author><wp:author_id>1</wp:author_id><wp:author_login>{cdata('alana')}</wp:author_login><wp:author_display_name>{cdata('Alana Kayfetz')}</wp:author_display_name></wp:author>
{chr(10).join(items)}
</channel>
</rss>
''')
print('wrote', out)
