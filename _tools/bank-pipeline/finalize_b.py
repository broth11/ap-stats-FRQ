# second half of finalize: runs after finalize.py in the same namespace (exec'd)

# ---- q26
retable('q26', 8, 15, [['Food Truck', 'Frequency'], ['Tasty Tacos', '84'], ['Magical Mac &amp; Cheese', '61'], ['Beautiful Boba', '49'], ['Bountiful Burgers', '35'], ['Delicious Desserts', '21']])
retable('q26', 20, 21, [['Minimum', 'Q1', 'Median', 'Q3', 'Maximum'], ['1.8', '4.9', '6.8', '8.7', '15.1']])
retable('q26', 23, 24, [['Mean', 'Median', 'Standard Deviation'], ['7.5 minutes', '6.8 minutes', '2.1 minutes']])
setb('q26', 'stem', 4, 'i. <b>Identify</b> the population and sample for this statistical study<br>ii. <b>Classify</b> each variable below as categorical or quantitative.')
setb('q26', 'stem', 17, 'ii. <b>Determine</b> whether the activities director’s claim that “about one quarter of the orders were from Delicious Desserts” is supported by the data. <b>Justify</b> your answer with an appropriate calculation.')
delb('q26', 'stem', 18)
setb('q26', 'stem', 29, 'ii. <b>Determine</b> which student’s wait time was more unusual relative to the other orders from the same night. <b>Justify</b> your answer using the z-scores.')
delb('q26', 'stem', 30)

# ---- plain-text maths in the typed format (q25, q26, q27)
FMT2_MATH = [
    (r'z=\(([0-9.]+) - ([0-9.]+)\)/([0-9.]+) = (-?[0-9.]+)', r'\\(z=\\frac{\1-\2}{\3}=\4\\)'),
    (r'(?<![0-9.])([0-9]+)/([0-9]+) = ([0-9.]+)', r'\\(\\frac{\1}{\2}=\3\\)'),
    (r'Q3 \+ 1\.5\(IQR\) = 10\.0 \+ 1\.5\(10\.0 - 6\.9\) = 14\.65', r'\\(Q_3+1.5(IQR)=10.0+1.5(10.0-6.9)=14.65\\)'),
    (r'Q1 - 1\.5\(IQR\) = 4\.9 - 1\.5\(8\.7 - 4\.9\) = -0\.8', r'\\(Q_1-1.5(IQR)=4.9-1.5(8.7-4.9)=-0.8\\)'),
    (r'10 \+ 1\.5\*\(10 - 6\.9\) = 14\.65', r'\\(10+1.5(10-6.9)=14.65\\)'),
    (r'4\.9 - 1\.5\*\(8\.7 - 4\.9\) = -0\.8', r'\\(4.9-1.5(8.7-4.9)=-0.8\\)'),
    (r'16\.8 &gt; 14\.65', r'\\(16.8>14.65\\)'),
    (r'1\.8 &gt; -0\.8', r'\\(1.8>-0.8\\)'),
    (r'\(2 &gt; 1\.5\)', r'(\\(2>1.5\\))'),
    (r'\(2\.25 &gt; 1\)', r'(\\(2.25>1\\))'),
    (r'\(T\)', r'\\(T\\)'),
    (r'\(X\)', r'\\(X\\)'),
    (r'P\(T &lt; 24\) = P\(Z &lt; -0\.80\) ≈ 0\.2119', r'\\(P(T<24)=P(Z<-0.80)\\approx 0.2119\\)'),
    (r'P\(T &lt; 24\) ≈ 0\.2119', r'\\(P(T<24)\\approx 0.2119\\)'),
    (r't = 28 \+ \(0\.253\)\(5\) ≈ 29\.27', r'\\(t=28+(0.253)(5)\\approx 29.27\\)'),
    (r'invNorm\(0\.60, 28, 5\) ≈ 29\.3', r'\\(\\text{invNorm}(0.60, 28, 5)\\approx 29.3\\)'),
    (r'n = 10 and p = P\(T &lt; 24\) ≈ 0\.2119', r'\\(n=10\\) and \\(p=P(T<24)\\approx 0.2119\\)'),
    (r'X ~ Binomial\(n = 10, p = 0\.2119\)', r'\\(X\\sim\\text{Binomial}(n=10,\\ p=0.2119)\\)'),
    (r'X ~ Binomial\(10, 0\.2119\)', r'\\(X\\sim\\text{Binomial}(10, 0.2119)\\)'),
    (r'n = 10 and p ≈ 0\.212', r'\\(n=10\\) and \\(p\\approx 0.212\\)'),
    (r'n = 10 and p = 0\.2119', r'\\(n=10\\) and \\(p=0.2119\\)'),
    (r'μ = np = 10\(0\.2119\) ≈ 2\.12', r'\\(\\mu=np=10(0.2119)\\approx 2.12\\)'),
    (r'P\(X ≥ 4\) = 1 - P\(X ≤ 3\) ≈ 0\.1427', r'\\(P(X\\ge 4)=1-P(X\\le 3)\\approx 0.1427\\)'),
    (r'1 - P\(X ≤ 3\) ≈ 0\.143', r'\\(1-P(X\\le 3)\\approx 0.143\\)'),
    (r'P\(X ≥ 4\) ≈ 0\.1427', r'\\(P(X\\ge 4)\\approx 0.1427\\)'),
    (r'0\.1427 is greater than 0\.05', r'\\(0.1427\\) is greater than \\(0.05\\)'),
]
for qid in ('q25', 'q26', 'q27'):
    q = by[qid]
    allb = list(q['stem']) + [b for p in q['parts'] for b in p['prompt']] + [b for p in q['parts'] for pt in p['points'] for b in pt['blocks']]
    for b in allb:
        if b.get('t') in ('p', 'li', 'label') and 'html' in b:
            h = b['html']
            for pat, rep in FMT2_MATH:
                h = re.sub(pat, rep, h)
            b['html'] = h

# ================================================================ metadata
META = {
 'q01': ('Laptop Advertisements', 3, ['1.2', '3.6', '3.9', '3.12', '3.13'], 'Two-proportion z-test'),
 'q02': ('Commute Survey', 1, ['1.6', '1.7', '1.8', '1.10', '1.11', '1.12'], 'Sampling, boxplots, investigative question'),
 'q03': ('Encryption Methods', 2, ['1.2', '1.6', '1.7', '1.8', '1.9', '1.10', '1.13'], 'Outliers, comparing distributions'),
 'q04': ('Income and Degree', 2, ['1.2', '1.3', '1.5', '1.6', '1.9', '1.10'], 'Proportions, dotplots, investigative question'),
 'q05': ('Gas Prices', 3, ['1.2', '1.10', '1.11', '4.1', '4.2', '4.3'], 'One-sample t-interval'),
 'q06': ('Voting Plans', 1, ['1.10', '1.11', '1.12', '2.1', '2.2'], 'Sampling methods, bias, graphs'),
 'q07': ('Refilling Stations', 4, ['2.8', '2.9', '4.6', '4.7', '4.8'], 'Expected value, two-sample t-interval'),
 'q08': ('Credit Card Fraud', 4, ['2.1', '2.2', '3.2', '3.3', '3.4'], 'Two-way table, one-proportion z-interval'),
 'q09': ('AppCapp and Memory', 1, ['1.2', '1.10', '1.11', '1.12', '1.13'], 'Observational study vs experiment, blocking'),
 'q10': ('FlexStart and Runners', 1, ['1.2', '1.10', '1.11', '1.12', '1.13'], 'Observational study vs experiment, blocking'),
 'q11': ('Passport Processing', 3, ['1.2', '1.10', '1.11', '4.6', '4.7', '4.8'], 'Two-sample t-interval'),
 'q12': ('Cardinal Weights', 2, ['1.2', '1.7', '1.10', '2.11'], 'z-scores and percentiles'),
 'q13': ('Car Auction', 3, ['1.2', '1.10', '1.11', '4.6', '4.7', '4.8'], 'Two-sample t-interval'),
 'q14': ('Bank Visits', 3, ['1.2', '1.11', '4.6', '4.9', '4.10'], 'Two-sample t-test'),
 'q15': ('Eye Pressure', 3, ['1.2', '1.13', '4.4', '4.5'], 'Paired t-test'),
 'q16': ('Plant Heights', 2, ['1.2', '1.7', '1.8', '1.9', '1.13', '4.9'], 'Boxplots, comparing distributions'),
 'q17': ('Raffle Entries', 4, ['2.10', '3.3', '3.4', '3.5', '3.6', '3.7'], 'Binomial probability, one-proportion z-test'),
 'q18': ('Sea Turtles', 3, ['1.2', '3.9', '3.12', '3.13'], 'Two-proportion z-test'),
 'q19': ('Television Viewing', 3, ['1.2', '1.10', '1.11', '3.2', '3.3', '3.4'], 'One-proportion z-interval'),
 'q20': ('Hydration and Health', 1, ['1.2', '1.10', '1.11', '1.12', '2.1', '2.2'], 'Sampling bias, mosaic plot, investigative question'),
 'q21': ('Fingerprints and Blood Type', 3, ['1.2', '3.14', '3.15'], 'Chi-square test for independence'),
 'q22': ('Blood Pressure Medicines', 2, ['2.1', '2.2'], 'Relative frequencies from a two-way table'),
 'q23': ('Income and Vacation', 2, ['5.1', '5.2', '5.3'], 'Correlation, linear model'),
 'q24': ('Height and Foot Length', 2, ['5.1', '5.3', '5.5'], 'Regression prediction, extrapolation'),
 'q25': ('Community Garden', 2, ['1.1', '1.2', '1.3', '1.4', '1.7', '1.8', '2.11'], 'Outliers, z-scores'),
 'q26': ('Food Truck Fridays', 2, ['1.1', '1.2', '1.3', '1.4', '1.7', '1.8', '2.11'], 'Outliers, z-scores'),
 'q27': ('Arena Departures', 4, ['2.9', '2.10', '2.11'], 'Normal and binomial probability'),
 'q28': ('Training Partners', 1, ['1.10', '1.11', '1.12', '1.13'], 'Observational study vs experiment'),
 'q29': ('Resort Visitor Ages', 2, ['1.5', '1.6', '1.7'], 'Median and range from a frequency table'),
 'q30': ('Walking Trails', 2, ['1.1', '1.3'], 'Relative frequency, comparing'),
}


def clean_html(h):
    h = h.replace('\xa0', ' ')
    h = re.sub(r'\\\(\s*\\\)', '', h)

    def fixm(m):
        seg = m.group(1)
        seg = re.sub(r'(?<=\d), ?(?=\d{3}(?!\d))', '{,}', seg)
        return '\\(' + seg + '\\)'
    h = re.sub(r'\\\((.*?)\\\)', fixm, h)
    h = re.sub(r'\s{2,}', ' ', h).strip()
    return h


def finish_blocks(bl, figs):
    out = []
    for b in bl:
        if b.get('_del'):
            continue
        t = b['t']
        if t in ('p', 'li', 'label'):
            h = clean_html(b['html'])
            plain = re.sub(r'<[^>]+>', '', H.unescape(h)).strip()
            if not plain or re.fullmatch(r"\\\(['\u2019]*\\\)", h.strip()):
                continue
            d = dict(t=t, h=h)
            if 'page' in b and b.get('y0') is not None:
                d['_src'] = [b['page'], b['y0'], b['y1']]
            if t == 'li':
                d['l'] = b.get('lvl', 1)
            if t == 'label':
                pl = plain.lower()
                d['k'] = ('kbd' if pl.startswith('standard keyboard') else 'earn' if 'earn this point' in pl else 'sol' if pl.startswith(('sample solution', 'model solution')) else 'lab')
            out.append(d)
        elif t == 'table':
            out.append(dict(t='table', h=clean_html(b['html'])))
        elif t == 'fig':
            figs.add(b['src'])
            out.append(dict(t='fig', src='img/bank/' + b['src']))
    return out


# q05 interpretation: dollar signs were swallowed by maths mode in the source
for n, idxs in ((1, (1, 5)), (2, (1,)), (3, (1,))):
    for i in idxs:
        sub('q05', f'E{n}', i, r'\\\(3\.32\\\)<i> and</i>3\.38', '$3.32 and $3.38')

# typed-format questions: drop the item number, join a paragraph the PDF split
for qid in ('q09', 'q10', 'q25', 'q26', 'q27'):
    st = by[qid]['stem']
    st[0]['html'] = re.sub(r'^<b>\d+\.</b>\s*', '', st[0]['html'])
setb('q25', 'stem', 4, 'i. <b>Identify</b> the population and sample for this statistical study<br>ii. <b>Classify</b> each variable below as categorical or quantitative.')
by['q25']['stem'][0]['html'] += ' ' + by['q25']['stem'][1]['html']
by['q25']['stem'][1]['_del'] = True

figs = set()
final = []
for q in Q:
    i = q['id']
    title, typ, topics, blurb = META[i]
    parts = []
    pts = 0
    for p in q['parts']:
        pp = dict(label=p['label'], prompt=finish_blocks(p['prompt'], figs), points=[])
        for pt in p['points']:
            pp['points'].append(dict(n=pt['n'], sub=pt['sub'], blocks=finish_blocks(pt['blocks'], figs)))
            pts += 1
        parts.append(pp)
    final.append(dict(id=i, n=int(i[1:]), title=title, type=typ, topics=topics, blurb=blurb, points=pts, fmt=q['fmt'],
                      stem=finish_blocks(q['stem'], figs), parts=parts, pdfPages=[q['start'], q['end']]))

dst = os.path.join(SITE, 'img', 'bank')
os.makedirs(dst, exist_ok=True)
for f in figs:
    shutil.copy(os.path.join(OUT, 'figs', f), os.path.join(dst, f))
json.dump(final, open(os.path.join(OUT, 'questions_final.json'), 'w'), ensure_ascii=False, indent=1)
print(len(final), 'questions;', len(figs), 'figures;', sum(q['points'] for q in final), 'points total')
