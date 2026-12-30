#!/usr/bin/env python3
"""每天从 qist 镜像抓 dianshi.json -> 按 sites.txt 白名单裁剪 -> 改成可直连地址 -> 输出 docs/marco.json"""
import json, os, re, sys, urllib.parse, urllib.request

BASE = 'https://qist.wyfc.qzz.io/'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WHITELIST = os.path.join(HERE, 'sites.txt')
OUT = os.path.join(ROOT, 'docs', 'marco.json')
UA = {'User-Agent': 'MarcoMovie/0.7.6'}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def absolutize(api):
    return BASE + urllib.parse.quote(api[2:], safe='/') if api.startswith('./') else api


def main():
    names = [l.strip() for l in open(WHITELIST, encoding='utf-8')
             if l.strip() and not l.strip().startswith('#')]
    cfg = json.loads(fetch(BASE + 'dianshi.json').decode('utf-8'))
    by_name = {(s.get('name') or '').strip(): s for s in cfg.get('sites', [])}
    kept, missing = [], []
    for n in names:
        (kept if n in by_name else missing).append(by_name.get(n, n))
    for m in missing:
        print('missing:', m)

    for s in kept:
        s['api'] = absolutize(str(s.get('api', '')))
        e = s.get('ext')
        if isinstance(e, str) and './' in e:
            s['ext'] = e.replace('./', BASE)
        elif isinstance(e, list):
            s['ext'] = [absolutize(x) if isinstance(x, str) and x.startswith('./') else x for x in e]

    spider = cfg.get('spider', '')
    if spider.startswith('./'):
        p = spider.split(';'); p[0] = absolutize(p[0]); spider = ';'.join(p)

    out = {'spider': spider, 'wallpaper': cfg.get('wallpaper', ''), 'sites': kept,
           'parses': cfg.get('parses', []), 'flags': cfg.get('flags', []),
           'doh': cfg.get('doh', []), 'rules': cfg.get('rules', []), 'ads': cfg.get('ads', [])}
    if cfg.get('danmaku'):
        out['danmaku'] = cfg['danmaku']

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f'{len(kept)}/{len(cfg.get("sites", []))} sites -> {OUT}')
    return 0 if kept else 1


if __name__ == '__main__':
    sys.exit(main())
