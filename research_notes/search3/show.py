import json,sys
d=json.load(open('ideas.json'))
for k in (sys.argv[1:] or d):
    v=d.get(k)
    if not v: print('##',k,'MISSING'); continue
    print('##',k,v['n'])
    for w in v['w'][:14]: print('  ',w['y'],(w['t']or'')[:125].encode('ascii','replace').decode(),'|',(w['doi']or'')[16:])
