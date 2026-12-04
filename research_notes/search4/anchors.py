"""Check anchor references against Crossref (title -> DOI, year, journal). Saves anchors.json"""
import json, urllib.request, urllib.parse, time
T = [
 'Why so many published sensitivity analyses are false: A systematic review of sensitivity analysis practices',
 'Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates',
 'Sensitivity analysis of environmental models: A systematic review with practical workflow',
 'The Exploratory Modeling Workbench: An open source toolkit for exploratory modeling, scenario discovery, and (multi-objective) robust decision making',
 'Thinking inside the box: A participatory, computer-assisted approach to scenario discovery',
 'Estimating multiparameter partial expected value of perfect information from a probabilistic sensitivity analysis sample: a nonparametric regression approach',
 'Uncertainty and global sensitivity analysis for the optimal design of distributed energy systems',
 'Characterization of input uncertainties in strategic energy planning models',
 'SALib: An open-source Python library for Sensitivity Analysis',
 'A unified approach to interpreting model predictions',
 'Bayesian optimization tariff design time-of-use demand charge Energy Policy 2024',
 'Optimal sizing of battery energy storage systems for peak shaving and demand response Bayesian optimization',
 'Global sensitivity analysis of fan coil air conditioning demand response case study of medium-sized office buildings',
 'Practical Bayesian Optimization of Machine Learning Algorithms',
 'A general framework for uncertainty analysis in energy systems models Morris method demand response',
 'Making the most of uncertainty: low-cost sampling Latin hypercube energy system model',
 'Quantifying the demand response potential of residential loads India',
]
out = []
for t in T:
    u = 'https://api.crossref.org/works?' + urllib.parse.urlencode({'query.bibliographic': t, 'rows': 2, 'select': 'DOI,title,issued,container-title,author'})
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=40))
        for it in r['message']['items'][:2]:
            au = ', '.join(a.get('family', '') for a in (it.get('author') or [])[:3])
            rec = dict(q=t[:60], doi=it['DOI'], title=(it.get('title') or [''])[0], year=(it.get('issued', {}).get('date-parts') or [[None]])[0][0], src=(it.get('container-title') or [''])[0], au=au)
            out.append(rec); print(rec['year'], '|', rec['au'], '|', rec['title'][:100], '|', rec['src'][:40], '|', rec['doi'])
    except Exception as e:
        print('FAIL', t[:50], e)
    print('-'); time.sleep(1.5)
json.dump(out, open('anchors.json', 'w', encoding='utf8'))
