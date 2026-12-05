"""Apply manual fixes + metadata to questions_raw.json and write the site data (bank-data.js) and figure images."""
import json, re, os, sys, shutil, html as H

SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(SP, 'out')
SITE = os.path.expanduser('~/ap-stats-FRQ')
Q = json.load(open(os.path.join(OUT, 'questions_raw.json')))
by = {q['id']: q for q in Q}


def blist(qid, where):
    q = by[qid]
    if where == 'stem':
        return q['stem']
    if where.startswith('P'):
        return [p for p in q['parts'] if p['label'] == where[1]][0]['prompt']
    L, n = where[0], int(where[1:])
    return [pt for p in q['parts'] if p['label'] == L for pt in p['points'] if pt['n'] == n][0]['blocks']


def setb(qid, where, idx, h, t=None):
    b = blist(qid, where)[idx]
    b['html'] = h
    if t:
        b['t'] = t


def sub(qid, where, idx, pat, rep):
    b = blist(qid, where)[idx]
    new = re.sub(pat, rep, b['html'])
    if new == b['html']:
        print('!! no change', qid, where, idx, pat[:60])
    b['html'] = new


def delb(qid, where, *idxs):
    bl = blist(qid, where)
    for i in idxs:
        bl[i]['_del'] = True


def tbl(rows, header=True):
    out = '<table>'
    for ri, r in enumerate(rows):
        tag = 'th' if (header and ri == 0) else 'td'
        out += '<tr>' + ''.join(f'<{tag}>{c}</{tag}>' for c in r) + '</tr>'
    return out + '</table>'


# ================================================================ manual fixes
setb('q03', 'stem', 4, '<i>encryption</i>: a process where information is scrambled and cannot be easily read<br><i>session duration</i>: how long the information is accessed')

# q04: the PDF lost dollar signs to maths mode
sub('q04', 'stem', 1, r'\\\(75, 000\\\)<i> or annual in comes that are greater than</i>75,000', '$75,000 or annual incomes that are greater than $75,000')
C = {
    1: ('an Associate degree', 'Associate degree', '$35,000', 'a Bachelor’s degree', '$60,000', 'the Associate degree'),
    2: ('an Associate degree', 'an Associate degree', '$35,000', 'a Master’s degree', '$85,000', 'an Associate degree'),
    3: ('a Bachelor’s degree', 'a Bachelor’s degree', '$60,000', 'a Master’s degree', '$85,000', 'a Bachelor’s degree'),
}
for n, (a1, a2, av, b_, bv, a3) in C.items():
    w = f'C{n}'
    setb('q04', w, 3, f'The median annual income of graduates with {a1} ({av}) is less than the median annual income of graduates with {b_} ({bv}).')
    setb('q04', w, 8, f'The response identifies that {a2} has a lower median annual income ({av}) than the median annual income for {b_} ({bv}).')
    setb('q04', w, 11, f'The response accurately reports the median annual income for {a3} ({av}), which is lower than the median annual income for {b_} ({bv}).')
for w in ('D1', 'D2'):
    sub('q04', w, 3, r'\\\(35, 000,\\\)<i> for a Bachelor</i> <i>sdegreeis</i> 60,000,', '$35,000, for a Bachelor’s degree is $60,000,')
setb('q04', 'D2', 8, 'Most annual incomes for the Associate degree are under $50,000. For the Bachelor’s degree, many of the annual incomes are under $85,000. For the Master’s degree, approximately 50% of annual incomes are $85,000 and above. Based on those observations, as the level of the highest degree increases, annual incomes also increase.')
delb('q04', 'D2', 9, 10, 11)
setb('q04', 'D2', 12, 'The average annual income for the Associate degree is $42,400, for the Bachelor’s degree is $68,200, and for the Master’s degree is $101,800. Based on the averages, as the level of the highest degree increases, annual income also increases.')
# q04 B1 duplicate-numerator glitch
setb('q04', 'B1', 9, '\\(\\frac{174}{300}= 0.58\\)')
delb('q04', 'B1', 10)

# q05
sub('q05', 'stem', 0, r'is \\\(3.35\\\)<i> with a sample standard deviation of</i>0.09\.', 'is $3.35 with a sample standard deviation of $0.09.')
setb('q05', 'D3', 1, 'The calculation for this procedure is \\(3.35 \\pm 2.04\\,\\frac{0.09}{\\sqrt{32}}\\), and the interval is \\((3.318, 3.382)\\).')

# q08 formula
setb('q08', 'D1', 1, 'Point Estimate \\(=\\frac{163}{1,257+11,698}\\approx 0.0126\\), so the confidence interval is \\(0.0126 \\pm 1.96\\left(\\sqrt{\\frac{(0.0126)(1-0.0126)}{12,955}}\\right)\\approx (0.011, 0.015)\\)')
delb('q08', 'D1', 2)

# q15
sub('q15', 'B1', 5, r'\\\(t =\\frac\{0\}\{.*?\}\}\\\)', r'\\(t =\\frac{\\bar{x}-\\mu_{0}}{\\frac{s}{\\sqrt{n}}}\\)')

# q17 (formula split across a page break)
setb('q17', 'C1', 5, 'The response accurately provides the formula for a one-sample <i>z</i>-test for a population proportion. \\(z =\\frac{\\hat{p}-p_{0}}{\\sqrt{\\frac{p_{0}(1-p_{0})}{n}}}\\)')
setb('q17', 'C1', 6, '\\(z =\\frac{0.365-0.34}{\\sqrt{\\frac{0.34(1-0.34)}{200}}}\\)')
delb('q17', 'C1', 7)

# q21 chi-square formula
setb('q21', 'B1', 5, 'The response accurately provides the formula for a chi-square test for independence, \\(\\chi^{2}= \\sum \\frac{(\\text{Observed Count} - \\text{Expected Count})^{2}}{\\text{Expected Count}}\\).')
delb('q21', 'B1', 6, 7, 8, 9)

# q22 duplicate fragments
setb('q22', 'A1', 4, 'The response accurately calculates the correct value with supporting work, \\(\\frac{337}{600}\\approx 0.562\\) or \\(\\frac{337}{600}\\approx 56.2\\%\\).')
delb('q22', 'A1', 5, 6)
setb('q22', 'A2', 4, 'The response accurately calculates the joint relative frequency as \\(\\frac{143}{600}\\) or \\(\\frac{143}{600}\\approx 0.238\\)')
delb('q22', 'A2', 5)

# ---- q25 / q26: unbordered tables in the typed format
def retable(qid, first, last, rows, header=True):
    bl = blist(qid, 'stem')
    bl[first] = dict(t='table', html=tbl(rows, header))
    for i in range(first + 1, last + 1):
        bl[i]['_del'] = True

retable('q25', 8, 13, [['Vegetable', 'Frequency'], ['Tomatoes', '68'], ['Cucumbers', '47'], ['Peppers', '39'], ['Squash', '28'], ['Other', '18']])
retable('q25', 17, 18, [['Minimum', 'Q1', 'Median', 'Q3', 'Maximum'], ['3.1', '6.9', '8.1', '10.0', '16.8']])
b20 = blist('q25', 'stem')[20]
b20['html'] = 'i. <b>Calculate</b> the z-score for the 13.4-pound basket. Show work for your calculations.'
blist('q25', 'stem').insert(20, dict(t='table', html=tbl([['Mean', 'Median', 'Standard Deviation'], ['8.6 pounds', '8.1 pounds', '2.4 pounds']])))


# q12 "z-score = ..." split into text + maths by the source
for w in ('B1', 'B2'):
    sub('q12', w, 4, r'\\\(z-\\\) score \\\(=', '<i>z</i>-score = \\\\(')
# q21 C5: three-row chi-square sum
rows = [
 '\\(\\chi^{2} =\\frac{(66-71.69)^{2}}{71.69}+\\frac{(99-112.19)^{2}}{112.19}+\\frac{(35-32.29)^{2}}{32.29}+\\frac{(101-84.83)^{2}}{84.83}+\\)',
 '\\(\\frac{(51-47.16)^{2}}{47.16}+\\frac{(91-73.80)^{2}}{73.80}+\\frac{(15-21.24)^{2}}{21.24}+\\frac{(41-55.80)^{2}}{55.80}+\\)',
 '\\(\\frac{(14-12.15)^{2}}{12.15}+\\frac{(15-19.01)^{2}}{19.01}+\\frac{(9-5.47)^{2}}{5.47}+\\frac{(13-14.37)^{2}}{14.37}\\approx 18.93\\)',
]
bl = blist('q21', 'C5')
bl[1]['html'] = 'The value of the test statistic is'; bl[1]['t'] = 'li'
bl[2]['html'] = rows[0]; bl[2]['t'] = 'p'
bl[3]['html'] = rows[1]; bl[3]['t'] = 'p'
bl.insert(4, dict(t='p', html=rows[2], x0=0))
bl[5]['html'] = 'and the <i>p</i>-value determined from a chi-square distribution with \\((3-1)(4-1)=6\\) degrees of freedom is approximately 0.0043.'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finalize_b.py')).read())
