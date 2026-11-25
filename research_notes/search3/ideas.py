import json,urllib.request,urllib.parse,time,os
F='ideas.json'; out=json.load(open(F,encoding='utf8')) if os.path.exists(F) else {}
DR='("demand response" OR "demand-side management" OR "demand flexibility" OR "load shifting")'
Q={
'rebound_outage':'(rebound OR "cold load pickup" OR payback) AND (outage OR "power cut" OR interruption OR "load shedding") AND ("smart meter" OR household) AND (data OR measured OR empirical)',
'rebound_outage_dr':DR+' AND ("cold load pickup" OR "post-outage") AND rebound',
'natural_exp':DR+' AND ("natural experiment" OR "quasi-experimental") AND (outage OR interruption OR "power cut")',
'rebound_measured':DR+' AND (rebound OR snapback OR payback) AND ("field data" OR "field experiment" OR "empirical" OR "measured") AND ("air conditioning" OR "air conditioner" OR thermostat)',
'rebound_micro_opt':'microgrid AND '+DR+' AND (rebound OR payback) AND (optimal OR optimization)',
'grap_diesel':'("diesel generator" OR "diesel generators") AND (ban OR prohibition OR "air pollution" OR "Graded Response Action Plan") AND (Delhi OR NCR) ',
'smog_dr':'(smog OR haze OR "PM2.5" OR aerosol) AND '+DR,
'smog_micro':'(smog OR haze OR "PM2.5" OR "air pollution episode") AND microgrid',
'fan_dr':DR+' AND ("ceiling fan" OR "fan-assisted" OR "elevated air movement" OR "personal comfort")',
'heat_safe':DR+' AND ("heat stress" OR "heat safety" OR "wet bulb" OR "heat index" OR "overheating risk" OR heatwave)',
'ups_dr':'(("inverter battery" OR "home inverter" OR "domestic inverter" OR UPS) AND (India OR Indian OR "South Asia" OR Pakistan OR Nigeria) AND (residential OR household) AND ("demand response" OR "load" OR charging))',
'tank_dr':DR+' AND ("overhead tank" OR "water tank" OR "domestic water pump" OR "building water supply" OR "water pumping") AND (residential OR building OR apartment)',
'ratchet':'("demand charge" OR "contract demand" OR "billing demand") AND (ratchet OR "contracted capacity") AND ("demand response" OR "load control" OR microgrid OR battery)',
'event_alloc':DR+' AND ("limited number of" OR "event budget" OR "optimal stopping" OR "number of events") AND ("dynamic programming" OR stochastic OR threshold)',
'humid':DR+' AND (humidity OR "wet-bulb" OR latent) AND ("air conditioning" OR cooling) AND (residential OR household)',
'tipping':DR+' AND ("critical participation" OR "optimal participation rate" OR "saturation" OR "tipping point" OR "critical penetration" OR "new peak" OR "rebound peak")',
'fatigue_size':'(microgrid OR battery) AND (sizing OR planning) AND '+DR+' AND (fatigue OR "response decay" OR persistence OR habituation)',
'cvr_india':'("conservation voltage reduction" OR "voltage sensitivity" OR "CVR factor") AND ("smart meter" OR household OR residential) AND (measured OR data) ',
'cvr_micro':'("conservation voltage reduction" OR "voltage-based demand response" OR "voltage-led") AND microgrid',
'carbon_tod_india':'("time-of-day" OR "time of day" OR "time-of-use") AND (tariff) AND (carbon OR emissions) AND India',
'cannibal':DR+' AND ("price-based" AND "incentive-based") AND (interaction OR interplay OR cannibal* OR overlap OR "diminishing") AND (battery OR storage)',
'soiling':'(soiling OR dust OR "panel cleaning" OR "cleaning schedule") AND ("demand response" OR "load shifting" OR microgrid)',
'wetstack':'("wet stacking" OR "low load" OR "minimum loading") AND diesel AND ("demand response" OR "demand side management" OR "controllable load" OR "dump load")',
'slab_tod':'("increasing block" OR slab OR telescopic) AND ("time-of-use" OR "time of day" OR "demand response") AND (India OR household)',
'climate_dr':DR+' AND ("climate change" OR "future climate" OR "CMIP6" OR "warming scenario") AND ("air conditioning" OR cooling OR microgrid) AND (potential OR value)',
'suppressed':'("suppressed demand" OR "latent demand" OR "unserved demand" OR "unmet demand") AND ("smart meter" OR outage) AND (estimation OR load) AND (India OR Africa OR "developing")',
'mathura':'(Mathura OR Bareilly) AND ("smart meter" OR electricity OR load)',
'outage_behaviour':'(outage OR "power cut" OR "load shedding") AND ("smart meter" OR "high-frequency") AND (consumption OR "load recovery" OR "catch-up") AND household AND (India OR Pakistan OR Nigeria OR "South Africa" OR Ghana OR Kenya)',
'rebound_india':'("rebound" OR "payback") AND ("air conditioner" OR "air conditioning") AND India AND (curtailment OR "demand response")',
'compound_event':'(microgrid OR "energy storage") AND ("compound event" OR "compound events" OR "joint dependence" OR copula) AND ("solar" AND outage)',
'fairness_micro':'(microgrid OR "energy community") AND '+DR+' AND (fairness OR equity) AND India',
'ac_stock':DR+' AND ("inverter air conditioner" OR "variable-speed" ) AND ("fixed-speed" OR "fixed speed") AND (aggregate OR population)',
'geyser':DR+' AND ("water heater" OR geyser) AND India',
'dr_fault':'("demand response") AND ("communication failure" OR "missing signal" OR "device failure" OR "connectivity") AND (residential OR thermostat) AND reliability',
}
def q(k,s,n=40):
    if k in out: return
    u='https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':'title_and_abstract.search:'+s.replace('*',''),'per-page':n,'select':'id,doi,title,publication_year,cited_by_count,abstract_inverted_index,primary_location'})
    r=None
    for t in range(4):
        try: r=json.load(urllib.request.urlopen(u,timeout=60));break
        except Exception as e: print(k,e);time.sleep(8)
    if not r: return
    L=[]
    for w in r['results']:
        a=w.get('abstract_inverted_index') or {};p={i:x for x,v in a.items() for i in v}
        L.append(dict(t=w['title'],y=w['publication_year'],doi=w['doi'],c=w['cited_by_count'],src=((w.get('primary_location')or{}).get('source')or{}).get('display_name'),a=' '.join(p[i] for i in sorted(p))))
    out[k]=dict(q=s,n=r['meta']['count'],w=L);json.dump(out,open(F,'w',encoding='utf8'))
for k,s in Q.items(): q(k,s);time.sleep(1.5)
for k in Q:
    v=out.get(k)
    if not v: print('##',k,'FAILED');continue
    print('##',k,v['n'])
    for w in v['w'][:11]: print('  ',w['y'],(w['t']or'')[:120],'|',(w['doi']or'')[16:])
