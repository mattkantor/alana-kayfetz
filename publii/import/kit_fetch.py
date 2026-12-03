# Dumps every Kit broadcast (with content) to kit_broadcasts.json next to this script.
# Usage: KIT_API_KEY=... python3 publii/import/kit_fetch.py
import json, os, sys, urllib.request, urllib.parse

key = os.environ.get('KIT_API_KEY') or sys.exit('set KIT_API_KEY')
out, after = [], None
while True:
    q = {'per_page': 500, **({'after': after} if after else {})}
    req = urllib.request.Request('https://api.kit.com/v4/broadcasts?' + urllib.parse.urlencode(q),
                                 headers={'X-Kit-Api-Key': key, 'Accept': 'application/json', 'User-Agent': 'blog-import-script'})
    data = json.load(urllib.request.urlopen(req))
    out += data['broadcasts']
    pg = data.get('pagination', {})
    if not pg.get('has_next_page'):
        break
    after = pg['end_cursor']

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit_broadcasts.json')
json.dump(out, open(path, 'w'), indent=1)
print(f'{len(out)} broadcasts -> {path}')
print('with content:', sum(1 for b in out if b.get('content')))
