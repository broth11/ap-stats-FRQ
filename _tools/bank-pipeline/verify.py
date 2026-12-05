import json,re,collections,html,sys
import pymupdf as fitz
doc=fitz.open('bank/bank.pdf')
Q=json.load(open('out/questions_raw.json'))
CMD=re.compile(r'\\(frac|hat|bar|sqrt|le|ge|ne|pm|approx|cdot|mu|sigma|alpha|beta|chi|pi|rho|lambda|theta|sum|times|ast|mathrm|text|to|Sigma|delta|Delta)(?![A-Za-z])')
def norm_html(h):
    h=re.sub(r'<[^>]+>','',h); h=html.unescape(h)
    h=CMD.sub('',h); h=h.replace('\\%','%')
    return collections.Counter(re.findall(r'[A-Za-z0-9]',h))
def norm_pdf(pn,y0,y1):
    pg=doc[pn-1]
    t=''
    for b in pg.get_text('dict')['blocks']:
        if b['type']!=0: continue
        for l in b['lines']:
            for s in l['spans']:
                if s['size']>100: continue
                if y0-2<=s['origin'][1]-4<=y1+2 or (y0-2<=(s['bbox'][1]+s['bbox'][3])/2<=y1+2): t+=s['text']
    t=t.replace('ˆ','').replace('¯','')
    return collections.Counter(re.findall(r'[A-Za-z0-9]',t))
bad=0
for q in Q:
    items=[('stem',b) for b in q['stem']]+[('P'+p['label'],b) for p in q['parts'] for b in p['prompt']]+[(f"{p['label']}{pt['n']}",b) for p in q['parts'] for pt in p['points'] for b in pt['blocks']]
    for w,b in items:
        if b['t'] not in ('p','li') or 'page' not in b or b.get('merged_break'): continue
        a=norm_html(b['html']); c=norm_pdf(b['page'],b['y0'],b['y1'])
        d1=a-c; d2=c-a
        if (sum(d1.values())>0 or 0<sum(d2.values())<=8) and not (sum(d1.values())==0 and sum(d2.values())>8):
            bad+=1
            print(q['id'],w,'p',b['page'],'extra-in-mine',dict(d1),'missing',dict(d2),'|',re.sub(r'<[^>]+>','',b['html'])[:80])
print(bad,'blocks differ')
