from openalex import *
Q={'gsa_dr_wide':'("demand response" OR "demand flexibility" OR "energy flexibility") AND ("global sensitivity" OR "Sobol" OR "Morris method" OR "variance-based sensitivity")',
'oos_household':'("demand response" OR "demand flexibility" OR "load flexibility") AND (household OR residential) AND ("out-of-sample" OR "unseen households" OR "held-out" OR "sample size" OR representativeness)',
'nhomes':'("demand response" OR flexibility) AND ("number of households" OR "aggregation size" OR "portfolio size") AND (residential OR household)',
'ctrl_rank':'("demand response" OR microgrid) AND ("rule-based") AND ("optimal" OR MILP OR "predictive control") AND "sensitivity"',
'voi':'("demand response" OR microgrid) AND ("value of information" OR "EVPI")',
'scenario_disc':'("demand response" OR microgrid) AND ("scenario discovery" OR PRIM OR "robust decision making")',
'interact':'"demand response" AND ("interaction effects" OR "Shapley effects" OR "dimension reduction" OR "active subspace")',
'emarc':'(eMARC OR Prayas) AND (electricity) AND (residential OR household OR load)',
'cn_gsa':'"需求响应" AND ("灵敏度" OR "敏感性")','cn_sample':'"需求响应" AND ("样本" OR "泛化")'}
for k,s in Q.items(): q(s,k,60);time.sleep(4)
for i,x in I.items():
    for m,y in M.items():
        if i+'|'+m not in out: q(' AND '.join(z for z in (DR,x,y) if z),i+'|'+m);time.sleep(3)
for k in Q:
    v=out.get(k); 
    if not v: continue
    print('##',k,v['n'])
    for w in v['w']: print('  ',w['y'],(w['t']or'')[:125],(w['doi']or'')[16:])
