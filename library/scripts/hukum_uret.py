"""site/data/k4/hukum.json üretir: rivayet numarası → dipnottaki hadis hükmü.
Önce okunarak yazılan hükümler (data/k4/hukum_okunan.json), kalanlarda hukum_kural.py kullanılır.
Kullanım: python3 library/scripts/hukum_uret.py"""
import collections, glob, gzip, json, os
from multiprocessing import Pool
from hukum_kural import hukum
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OKUNAN = json.load(open(f'{KOK}/data/k4/hukum_okunan.json', encoding='utf8'))['hukum']

def ayet(p):
    return [(x['id'], hukum(x['tahric'])) for x in json.load(gzip.open(p, 'rt', encoding='utf8'))['k4'] if x['tahric']]

if __name__ == '__main__':
    H, kural = {}, {}
    with Pool() as P:
        for L in P.imap_unordered(ayet, glob.glob(f'{KOK}/site/data/x/*/*.json.gz'), 40):
            kural.update(L)
    H.update(kural)
    H.update({int(k): v or None for k, v in OKUNAN.items()})
    E = collections.defaultdict(list)
    for i, v in sorted(H.items()):
        if v: E[v].append(i)
    json.dump({'aciklama': "Mevsûa dipnotundaki hadis hükmü. Listede olmayan rivayette hüküm yok ya da tek sözle özetlenemiyor.", 'etiket': E},
              open(f'{KOK}/site/data/k4/hukum.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    # kuralın sınanması: okunan kayıtlarda kural ne derdi?
    ES = {'ceyyid': 'hasen', 'bâtıl': 'mevzû'}
    dolu = [(ES.get(v, v), kural.get(int(k))) for k, v in OKUNAN.items() if kural.get(int(k))]
    print({k: len(v) for k, v in E.items()}, '| kural etiketi:', len(dolu), 'okunanla aynı:', sum(a == b for a, b in dolu))
