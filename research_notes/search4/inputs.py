"""OpenAlex searches on INPUT CONDITIONS of demand response models (search 4). Saves inputs.json. Run: python inputs.py
Without a key, OpenAlex gives a small free daily budget (resets at midnight UTC). A free key has its own budget: put it in the
OPENALEX_API_KEY environment variable or in openalex_key.txt next to this script (that file is kept out of git; the key is never printed)."""
import json, urllib.request, urllib.parse, time, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
F = 'inputs.json'; out = json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
KEY = os.environ.get('OPENALEX_API_KEY') or (open('openalex_key.txt').read().strip() if os.path.exists('openalex_key.txt') else '')
DR = '("demand response" OR "demand-side management" OR "demand side management" OR "demand flexibility" OR "load shifting")'
Q = {
 'gsa_dr': DR + ' AND ("global sensitivity" OR Sobol OR "Morris method" OR "elementary effects" OR "variance-based sensitivity")',
 'gsa_micro': 'microgrid AND ("global sensitivity analysis" OR Sobol OR "Morris method" OR "elementary effects")',
 'surrogate_dr': DR + ' AND (surrogate OR metamodel OR emulator) AND (optimization OR optimisation OR design)',
 'bo_dr': DR + ' AND ("Bayesian optimization" OR "Bayesian optimisation" OR "Gaussian process") AND (design OR parameter OR incentive OR tariff)',
 'scen_disc': '("scenario discovery" OR "patient rule induction" OR "PRIM algorithm") AND (energy OR electricity OR microgrid OR "demand response")',
 'scen_disc_dr': '("scenario discovery" OR "patient rule induction") AND ("demand response" OR "demand-side" OR flexibility OR microgrid)',
 'shap_dr': DR + ' AND (SHAP OR "Shapley additive" OR "explainable artificial intelligence" OR "explainable machine learning")',
 'shap_micro': 'microgrid AND (SHAP OR "Shapley additive" OR "explainable machine learning") AND (sizing OR planning OR design OR operation)',
 'uq_micro': 'microgrid AND (sizing OR planning) AND ("parameter uncertainty" OR "uncertainty quantification" OR "input uncertainty") AND sensitivity',
 'program_design': DR + ' AND ("program design" OR "programme design" OR "event duration" OR "notification time" OR "event frequency") AND (optimal OR optimization OR optimisation)',
 'incentive_opt': '("incentive-based demand response" OR "incentive based demand response") AND ("optimal incentive" OR "incentive rate" OR "incentive design") AND (microgrid OR community OR residential)',
 'tou_window': '("time-of-use" OR "time of use" OR "time-of-day") AND ("period partition" OR "period division" OR "time period partition" OR "peak window" OR "peak period definition" OR "tariff design")',
 'voi_dr': DR + ' AND ("value of information" OR "expected value of perfect information" OR "value of perfect information")',
 'voi_micro': '(microgrid OR "energy system planning") AND ("value of information" OR "expected value of perfect information" OR "expected value of sample information")',
 'participation_sens': DR + ' AND ("participation rate" OR "penetration level" OR enrolment OR enrollment) AND (microgrid OR community) AND (sensitivity OR optimal)',
 'rebound_param': DR + ' AND (rebound OR payback OR "load recovery") AND (sensitivity) AND (microgrid OR community OR residential)',
 'ml_dr_micro': DR + ' AND ("machine learning" OR "deep learning" OR "reinforcement learning") AND microgrid',
 'exploratory': '("exploratory modelling" OR "exploratory modeling" OR "robust decision making" OR "deep uncertainty") AND ("demand response" OR microgrid OR "demand-side")',
 'interaction': DR + ' AND ("interaction effects" OR "interaction effect" OR "second-order" ) AND ("sensitivity analysis")',
 'india_sens': DR + ' AND India AND ("sensitivity analysis") AND (residential OR microgrid OR household)',
 'potential_uq': '("demand response potential" OR "flexibility potential" OR "load flexibility") AND (uncertainty OR "sensitivity analysis") AND (residential OR household)',
 'active_learning': '("active learning" OR "adaptive sampling" OR "sequential design") AND surrogate AND ("energy system" OR microgrid OR "power system" OR building)',
 'inverse_dr': ('("inverse optimization" OR "inverse optimisation" OR "inverse reinforcement" OR "inverse problem") AND ' + DR),
 'tariff_surrogate': DR + ' AND tariff AND (surrogate OR "machine learning" OR "neural network") AND (design OR optimization) AND (residential OR microgrid)',
 'feasible_region': DR + ' AND ("feasible region" OR "operating envelope" OR "break-even" OR "breakeven" OR "cost-effective") AND (sensitivity OR conditions) AND (microgrid OR residential)',
 'robust_design_dr': DR + ' AND ("robust design" OR "robust optimization" OR "robust optimisation") AND ("parameter" OR "input") AND microgrid AND planning',
 # our exact combination (added 5 Dec 2026)
 'combo_gsa_prim': DR + ' AND ("global sensitivity" OR Sobol) AND ("scenario discovery" OR "patient rule induction" OR PRIM)',
 'combo_gsa_voi': DR + ' AND ("global sensitivity" OR Sobol) AND ("value of information" OR "expected value of perfect information")',
 'combo_res_micro_gsa': DR + ' AND (residential OR household OR community) AND microgrid AND ("global sensitivity" OR Sobol)',
 'combo_forecast_charge': DR + ' AND ("forecast error" OR "forecast uncertainty") AND ("demand charge" OR "peak charge" OR "capacity charge") AND (residential OR community OR microgrid)',
}
def q(k, s, n=30):
    if k in out: return
    par = {'filter': 'title_and_abstract.search:' + s, 'per-page': n, 'sort': 'cited_by_count:desc',
           'select': 'id,doi,title,publication_year,cited_by_count,abstract_inverted_index,primary_location,authorships'}
    if KEY: par['api_key'] = KEY
    u = 'https://api.openalex.org/works?' + urllib.parse.urlencode(par)
    r = None
    for t in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=40)); break
        except Exception as e:
            print(k, str(e).replace(KEY, '***') if KEY else e); time.sleep(10)
            if getattr(e, 'code', 0) == 429: print('OpenAlex budget used up: try again after midnight UTC, or add a free key'); raise SystemExit(1)
    if not r: return
    L = []
    for w in r['results']:
        a = w.get('abstract_inverted_index') or {}; p = {i: x for x, v in a.items() for i in v}
        au = [x['author']['display_name'] for x in (w.get('authorships') or [])[:3]]
        L.append(dict(t=w['title'], y=w['publication_year'], doi=w['doi'], c=w['cited_by_count'], au=au, src=((w.get('primary_location') or {}).get('source') or {}).get('display_name'), a=' '.join(p[i] for i in sorted(p))))
    out[k] = dict(q=s, n=r['meta']['count'], w=L); json.dump(out, open(F, 'w', encoding='utf8')); print('done', k, r['meta']['count'], flush=True)
for k, s in Q.items():
    q(k, s); time.sleep(2)
for k in Q:
    v = out.get(k)
    if not v: print('##', k, 'FAILED'); continue
    print('##', k, v['n'])
    for w in v['w'][:8]: print('  ', w['y'], w['c'], (w['t'] or '')[:110], '|', (w['doi'] or '')[16:])
