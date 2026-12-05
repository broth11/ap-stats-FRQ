import json,re,os
import pymupdf as fitz
doc=fitz.open('bank/bank.pdf')
Q=json.load(open('out/questions_final.json'))
os.makedirs('out/chk2',exist_ok=True)
rows=[]
for q in Q:
    allb=[('stem',b) for b in q['stem']]+[(f"P{p['label']}",b) for p in q['parts'] for b in p['prompt']]+[(f"{p['label']}{pt['n']}",b) for p in q['parts'] for pt in p['points'] for b in pt['blocks']]
    for w,b in allb:
        if b['t'] in('p','li') and '_src' in b and re.search(r'\\(frac|sqrt|sum|bar|hat)|\\text',b['h']):
            pn,y0,y1=b['_src']
            name=f"{q['id']}_{w}_{len(rows)}.png"
            clip=fitz.Rect(30,max(62,y0-8),585,min(768,y1+14))
            doc[pn-1].get_pixmap(matrix=fitz.Matrix(2,2),clip=clip,alpha=False).save('out/chk2/'+name)
            rows.append((q['id'],w,pn,name,b['h']))
out=["<!doctype html><meta charset=utf8><link rel=stylesheet href=katex.css><style>body{font:15px Georgia;max-width:1150px;margin:10px auto}.r{display:grid;grid-template-columns:1fr 1fr;gap:12px;border-top:2px solid #888;padding:6px 0;align-items:start}.r img{max-width:100%;border:1px solid #ccc}.id{font:12px monospace;background:#eee;grid-column:1/3;padding:2px 6px}</style>"]
for q,w,pn,name,h in rows:
    out.append(f"<div class=r><div class=id>{q} {w} pdf p{pn}</div><div><img src='chk2/{name}'></div><div>{h}</div></div>")
out.append("<script src=katex.js></script><script src=auto-render.js></script><script>renderMathInElement(document.body,{delimiters:[{left:'\\\\(',right:'\\\\)',display:false}],throwOnError:false})</script>")
open('out/gallery2.html','w').write('\n'.join(out)); print(len(rows),'blocks')
