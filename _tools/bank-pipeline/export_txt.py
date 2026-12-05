import json,re,sys,html
Q=json.load(open('out/questions_raw.json'))
def t(b):
    if b['t'] in('p','li','label'):
        h=b['html']; h=re.sub(r'</?b>','**',h); h=re.sub(r'</?i>','_',h); h=html.unescape(h)
        return ('  - ' if b['t']=='li' else ('## ' if b['t']=='label' and False else ''))+h
    if b['t']=='table':
        rows=re.findall(r'<tr>(.*?)</tr>',b['html'])
        return '[TABLE] '+' || '.join(' | '.join(re.sub(r'<[^>]+>','',c) for c in re.findall(r'<t[hd]>(.*?)</t[hd]>',r)) for r in rows)
    if b['t']=='fig': return f"[FIG {b['src']}]"
    return ''
ids=sys.argv[1:]
ONLYQ = 'ONLYQ' in ids
ids=[i for i in ids if i!='ONLYQ']
for q in Q:
    if ids and q['id'] not in ids: continue
    print(f"##### {q['id']} (fmt{q['fmt']})")
    print('STEM:'); [print(' ',t(b)) for b in q['stem'] if t(b)]
    for p in q['parts']:
        print(f" PART {p['label']}:")
        [print('   >',t(b)) for b in p['prompt'] if t(b)]
        if ONLYQ: continue
        for pt in p['points']:
            print(f"   POINT {pt['n']} {pt['sub']}")
            [print('     ',t(b)) for b in pt['blocks'] if t(b)]
