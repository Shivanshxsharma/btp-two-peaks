import json,urllib.request,urllib.parse,time,os,sys
DR='("demand response" OR "demand-side management" OR "demand flexibility" OR "load shifting")'
I={'tariff':'("time-of-use" OR tariff OR "real-time price" OR "price ratio")','participation':'(participation OR "response rate" OR enrollment)','rebound':'(rebound OR payback OR snapback)',
'override_fatigue':'(override OR fatigue OR "opt-out" OR "consumer comfort")','battery':'(battery OR "energy storage")','solar':'(photovoltaic OR solar OR wind)','weather':'("outdoor temperature" OR weather OR climate OR heatwave)',
'home_sample':'("sample size" OR "number of households" OR "number of buildings" OR "subset of households" OR bootstrap)','controller':'("rule-based" AND (optimization OR "model predictive"))','flex_share':'("flexible load" OR "shiftable load" OR elasticity)',
'incentive':'(incentive OR compensation)','forecast':'("forecast error" OR "forecast uncertainty" OR "prediction error")','carbon':'("carbon price" OR emissions)','outage':'(outage OR "power cut" OR resilience)','equity':'("low-income" OR equity OR fairness)','time_resolution':'("time resolution" OR "temporal resolution" OR granularity)','baseline':'("customer baseline" OR "baseline load")'}
M={'any':'','sens':'"sensitivity analysis"','global':'("global sensitivity" OR Sobol OR Morris OR "variance-based" OR "active subspace" OR "Shapley effects")','india':'(India OR Indian)'}
out=json.load(open('openalex.json')) if os.path.exists('openalex.json') else {}
def q(s,k,n=25):
    if k in out: return
    u='https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'title_and_abstract.search:'+s,'per-page':n,'select':'id,doi,title,publication_year,cited_by_count,abstract_inverted_index,primary_location'})
    for t in range(3):
        try: r=json.load(urllib.request.urlopen(u,timeout=60));break
        except Exception as e: print(k,e);time.sleep(5);r=None
    if not r: return
    L=[]
    for w in r['results']:
        a=w.get('abstract_inverted_index') or {};p={i:x for x,v in a.items() for i in v}
        L.append(dict(t=w['title'],y=w['publication_year'],doi=w['doi'],c=w['cited_by_count'],src=((w.get('primary_location')or{}).get('source')or{}).get('display_name'),a=' '.join(p[i] for i in sorted(p))))
    out[k]=dict(q=s,n=r['meta']['count'],w=L);json.dump(out,open('openalex.json','w'))
if __name__=='__main__':
    for i,x in I.items():
        for m,y in M.items(): q(' AND '.join(z for z in (DR,x,y) if z),i+'|'+m); time.sleep(.3)
    print('%-16s'%'',*M)
    for i in I: print('%-16s'%i,*[out.get(i+'|'+m,{}).get('n') for m in M])
