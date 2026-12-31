#!/usr/bin/env python3
import collections,hashlib,json,pathlib,random,sys
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'frozen/v2'))
import verifier as V
pool=json.loads((ROOT/'candidate_pool.json').read_text())
files=['pr97-items.json','pr98-devset.json','pr99-items.json','pr99-candidates.json','pr102-items.json']
def strings(x):
    if isinstance(x,str):yield x
    elif isinstance(x,list):
        for v in x:yield from strings(v)
    elif isinstance(x,dict):
        for v in x.values():yield from strings(v)
def shingles(text):
    w=V.tokens(text)
    return {' '.join(w[i:i+8]) for i in range(max(0,len(w)-7))}
old_shingles=set()
for name in files:
    for text in strings(json.loads((ROOT/name).read_text())):
        old_shingles.update(shingles(text))
excludes={0:'methodological sample count',5:'threshold-only sentence, no separate estimate',15:'semicolon fragment',21:'definition not finding',32:'semicolon fragment',35:'ratio notation selects denominator 10',38:'methodological sample count',39:'highlight duplicates later enrollment comparison',40:'heading glued to sentence and denominator not outcome',49:'heading glued to sentence'}
order=sorted(range(len(pool)),key=lambda i:(pool[i]['source_key'],pool[i]['sentence']))
random.Random(20261202).shuffle(order)
chosen=[];per=collections.Counter();decisions=[];seen=set()
for i in order:
    item=pool[i];key=item['source_key'];reason=excludes.get(i,'')
    signature=json.dumps([key,item['key_value'],item['key_scope']],sort_keys=True)
    if not reason and shingles(item['sentence']) & old_shingles:reason='8-word overlap with prior entry/development/candidate record'
    if not reason and signature in seen:reason='duplicate source/value/scope signature'
    if not reason and per[key]>=10:reason='source quota already 10'
    if reason:
        decisions.append(dict(pool_index=i,status='OBSERVED',decision='REJECT',reason=reason));continue
    chosen.append(dict(pool_index=i,**item));per[key]+=1;seen.add(signature)
    decisions.append(dict(pool_index=i,status='OBSERVED',decision='ACCEPT',reason='eligible; no old 8-word overlap; distinct signature; source quota not full'))
    if len(chosen)==30:break
assert len(chosen)==30,(len(chosen),per)
result={'status':'OBSERVED','seed':20261202,'n_pool':len(pool),'n_selected':len(chosen),'per_source':dict(per),'items':chosen,'decisions':decisions,'predefined_exclusions':excludes,'excluded_prior_files':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in files},'old_8word_shingles_count':len(old_shingles)}
(ROOT/'chosen.json').write_text(json.dumps(result,indent=2)+'\n')
print('OBSERVED chosen:',len(chosen),dict(per));print('\n'.join(str(x['pool_index'])+' '+x['source_key']+' '+x['sentence'] for x in chosen))
