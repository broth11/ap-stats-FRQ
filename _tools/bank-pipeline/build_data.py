import json,os
Q=json.load(open('out/questions_final.json'))
def strip(o):
    if isinstance(o,dict): return {k:strip(v) for k,v in o.items() if k!='_src'}
    if isinstance(o,list): return [strip(x) for x in o]
    return o
Q=strip(Q)
T=json.load(open('/tmp/ced_topics.json'))
data=dict(
 types=[
  dict(n=1,name='Q1',title='Formulate questions and collect data',blurb='Multi-focus on Practices 1 and 2: sampling, study design, investigative questions.'),
  dict(n=2,name='Q2',title='Analyze data and interpret results',blurb='Multi-focus on Practices 3 and 4: graphs, summary statistics, comparing distributions, regression.'),
  dict(n=3,name='Q3',title='Inference',blurb='A hypothesis test or a confidence interval, from variables to conclusion.'),
  dict(n=4,name='Q4',title='Multi-focus: collect, analyze, interpret',blurb='Multi-focus on Practices 2, 3 and 4: probability and distributions, then inference reasoning.'),
 ],
 units={1:'Exploring One-Variable Data and Collecting Data',2:'Probability, Random Variables, and Probability Distributions',3:'Inference for Categorical Data: Proportions',4:'Inference for Quantitative Data: Means',5:'Regression Analysis'},
 topics=T, questions=Q)
js='window.APBANK='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n'
open(os.path.expanduser('~/ap-stats-FRQ/data.js'),'w').write(js)
print(len(js)//1024,'KB')
