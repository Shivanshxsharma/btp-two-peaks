"""Semantic Scholar bulk searches on INPUT CONDITIONS of demand response models (OpenAlex daily quota was used up). Saves s2.json. Run: python s2.py"""
import json, urllib.request, urllib.parse, time, os
F = 's2.json'; out = json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
DR = '("demand response" | "demand side management" | "demand-side management" | "demand flexibility" | "load shifting")'
Q = {
 'gsa_dr': DR + ' + (sobol | "global sensitivity" | "morris method" | "elementary effects" | "variance-based")',
 'gsa_micro': 'microgrid + (sobol | "global sensitivity" | "morris method" | "elementary effects")',
 'sens_dr_micro': DR + ' + "sensitivity analysis" + microgrid',
 'surrogate_dr': DR + ' + (surrogate | metamodel | emulator) + (optimization | optimisation | design)',
 'bo_dr': DR + ' + ("bayesian optimization" | "bayesian optimisation" | "gaussian process")',
 'scen_disc_energy': '("scenario discovery" | "patient rule induction") + (energy | electricity | power)',
 'scen_disc_dr': '("scenario discovery" | "patient rule induction") + ("demand response" | flexibility | microgrid | "demand side")',
 'shap_dr': DR + ' + (shap | "shapley additive" | explainable)',
 'shap_micro': 'microgrid + (shap | "shapley additive" | "explainable machine learning")',
 'program_design': DR + ' + ("program design" | "programme design" | "event duration" | "notification time" | "event frequency")',
 'incentive_opt': '("incentive-based demand response" | "incentive based demand response") + ("optimal incentive" | "incentive rate" | "incentive design")',
 'tou_window': '("time-of-use" | "time of use") + ("period partition" | "period division" | "peak window" | "time period partition")',
 'voi_dr': DR + ' + ("value of information" | "value of perfect information")',
 'voi_energy': '("expected value of perfect information" | "expected value of partial perfect information" | evppi) + (energy | electricity | microgrid)',
 'participation': DR + ' + ("participation rate" | "penetration level" | enrolment | enrollment) + (microgrid | community) + sensitivity',
 'rebound_sens': DR + ' + (rebound | payback) + sensitivity + (microgrid | community | residential)',
 'ml_dr_micro': DR + ' + ("machine learning" | "deep learning" | "reinforcement learning") + microgrid',
 'exploratory': '("exploratory modelling" | "exploratory modeling" | "robust decision making" | "deep uncertainty") + ("demand response" | microgrid | "demand side")',
 'india_sens': DR + ' + India + "sensitivity analysis"',
 'potential_uq': '("demand response potential" | "flexibility potential") + (uncertainty | "sensitivity analysis")',
 'inverse_dr': '("inverse optimization" | "inverse optimisation") + ("demand response" | "price-responsive" | "price responsive")',
 'tariff_bo': '(tariff | "time-of-use") + ("bayesian optimization" | "bayesian optimisation" | surrogate) + design',
 'feasible': DR + ' + ("break-even" | breakeven | "cost-effective" | "feasible region") + microgrid + sensitivity',
 'robust_design': DR + ' + ("robust optimization" | "robust optimisation") + microgrid + (sizing | planning)',
 'interaction': DR + ' + ("interaction effects" | "interaction effect" | "joint effect") + sensitivity',
 'uq_micro': 'microgrid + (sizing | planning) + ("uncertainty quantification" | "parameter uncertainty") + sensitivity',
 'oat_critique': '("one-at-a-time" | "one at a time" | OAT) + "sensitivity analysis" + (energy | electricity | "power system")',
}
def q(k, s):
    if k in out: return True
    u = 'https://api.semanticscholar.org/graph/v1/paper/search/bulk?' + urllib.parse.urlencode({'query': s, 'fields': 'title,year,citationCount,externalIds,venue,authors,abstract', 'sort': 'citationCount:desc'})
    for t in range(6):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=60)); break
        except Exception as e:
            print(k, 'retry', t, e, flush=True); time.sleep(25 + 15 * t)
    else:
        return False
    L = [dict(t=w.get('title'), y=w.get('year'), c=w.get('citationCount'), doi=(w.get('externalIds') or {}).get('DOI'), arxiv=(w.get('externalIds') or {}).get('ArXiv'), src=w.get('venue'),
              au=[a['name'] for a in (w.get('authors') or [])[:3]], a=w.get('abstract') or '') for w in (r.get('data') or [])[:40]]
    out[k] = dict(q=s, n=r.get('total'), w=L); json.dump(out, open(F, 'w', encoding='utf8')); print('done', k, r.get('total'), flush=True); return True
for k, s in Q.items():
    q(k, s); time.sleep(22)
for k in Q:
    v = out.get(k)
    if not v: print('##', k, 'FAILED'); continue
    print('##', k, v['n'])
    for w in v['w'][:8]: print('  ', w['y'], w['c'], (w['t'] or '')[:110], '|', w['doi'] or ('arXiv:' + w['arxiv'] if w['arxiv'] else ''))
