"""Tiny Wikimedia Commons helper: search files, show licence/author/size, download a scaled copy."""
import sys, json, time, urllib.parse, urllib.request
UA = {'User-Agent': 'SkandObjTavlor/0.1 (hobby modding script; python-urllib)'}
API = 'https://commons.wikimedia.org/w/api.php'
def get(params):
    params['format'] = 'json'
    req = urllib.request.Request(API + '?' + urllib.parse.urlencode(params), headers=UA)
    for t in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            err = e; time.sleep(2 + 3 * t)
    raise err
def search(q, n=8):
    r = get({'action': 'query', 'list': 'search', 'srnamespace': 6, 'srlimit': n, 'srsearch': q})
    return [x['title'] for x in r.get('query', {}).get('search', [])]
def info(title, width=2048):
    r = get({'action': 'query', 'titles': title, 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': width})
    p = next(iter(r['query']['pages'].values()))
    ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
    g = lambda k: (m.get(k, {}).get('value') or '')[:120]
    return {'title': title, 'w': ii['width'], 'h': ii['height'], 'thumb': ii.get('thumburl') or ii['url'], 'page': ii['descriptionurl'],
            'license': g('LicenseShortName'), 'artist': g('Artist'), 'date': g('DateTimeOriginal'), 'copyrighted': g('Copyrighted')}
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'search':
        for q in sys.argv[2:]:
            print('##', q); [print('  ', t) for t in search(q)]; time.sleep(6)
    elif cmd == 'info':
        for t in sys.argv[2:]:
            print(json.dumps(info(t), ensure_ascii=False)); time.sleep(6)
    elif cmd == 'get':   # get <title> <outfile> [width]
        i = info(sys.argv[2], int(sys.argv[4]) if len(sys.argv) > 4 else 2048)
        data = urllib.request.urlopen(urllib.request.Request(i['thumb'], headers=UA), timeout=60).read()
        open(sys.argv[3], 'wb').write(data); print(len(data), 'bytes', json.dumps(i, ensure_ascii=False))
def cat(c, n=60):
    r = get({'action': 'query', 'list': 'categorymembers', 'cmtitle': c, 'cmlimit': n, 'cmtype': 'file|subcat'})
    return [x['title'] for x in r.get('query', {}).get('categorymembers', [])]
if __name__ == '__main__' and sys.argv[1] == 'cat':
    for c in sys.argv[2:]:
        print('##', c); [print('  ', t) for t in cat(c)]; time.sleep(6)
