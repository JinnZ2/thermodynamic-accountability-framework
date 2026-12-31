#!/usr/bin/env python3
"""Rebuild the fixed pre-output selection and keys. No network or reader/scorer calls."""
from pathlib import Path
import json,hashlib,re,sys,random
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'frozen/v2'))
import sample_items as M
MEASURANDS={
0:'unemployment by marital status among mothers of very young offspring',
1:'employment in management, professional, and related occupations by nativity',
2:'labor force participation by sex among the native born',
4:'labor force participation by nativity among mothers of school-age offspring',
5:'the monthly survey size underlying the family employment statistics',
6:'the age range with highest usual weekly earnings by sex',
7:'the annual increase in unionization by sex',
8:'the highest-earning decile threshold among advanced-degree holders by sex',
9:'the share who worked during the reference calendar year by race and ethnicity',
10:'employment-population ratios by sex among the foreign born',
11:'unemployment by sex among the foreign born',
12:'employment in municipal government by disability status',
13:'full-time employment by sex among those with work experience',
15:'work-experience unemployment by sex',
16:'having an employed member among families with an unemployed member, by family type',
18:'median weekly earnings by educational attainment',
21:'stability of work-experience unemployment by ethnicity and race',
24:'labor force participation among mothers by age of offspring',
25:'the percentage represented by a union',
27:'the share of families with an unemployed person by race',
28:'unemployment by race and ethnicity among people with a disability',
29:'increases in work-experience unemployment by race',
33:'earnings ratios by sex and race or ethnicity',
34:'the historical union-membership-rate gap by sex',
35:'unemployment by race among people with a disability',
40:'median weekly earnings of full-time employees in the reference quarter',
42:'weekly earnings for nonunion versus union employees',
43:'the annual unemployment-rate increase by sex among people with a disability',
54:'the unionization rate by sex',
60:'the monthly survey size underlying the disability employment statistics',
}
def shingles(text):
    w=M.V.tokens(text);return {' '.join(w[i:i+8]) for i in range(len(w)-7)}
def main():
    sources=json.loads((P/'sources.json').read_text()); old_sh=set()
    for f in sorted((P/'exclusion').glob('*')):old_sh|=shingles(f.read_text())
    cs=[]
    starts={'forbrn':'The unemployment rate for the foreign born','union2':'The union membership rate','disabl':'In 2025, 22.8','wkyeng':'Median weekly earnings','work':'There were 14.7','famee':'In 2025, 5.7'}
    for k in sorted(sources):
        text=(P/'sources'/f'{k}.txt').read_text();text=text[text.index(starts[k]):]
        text=re.sub(r' __+.*?\|_+\|','',text,flags=re.S)
        for s in M.sentences(text):
            nums,vs=M.values(s);hits=M.matched(s)
            if not vs or len(nums)>8 or any(x in s for x in M.REF_MARKS) or not any(c!='time' for c in hits):continue
            if shingles(s)&old_sh:continue
            cs.append(dict(source_key=k,url=sources[k]['url'],sentence=s,**M.make_keys(s)))
    cs.sort(key=lambda x:(x['source_key'],x['sentence']));random.Random(20261202).shuffle(cs)
    counts={};seen=set();items=[]
    for i,c in enumerate(cs):
        c['order']=i
        if c['sentence'].endswith('the u.s.') or 'presented separately.)' in c['sentence']:c['status']='R_FRAGMENT';continue
        if counts.get(c['source_key'],0)>=5:c['status']='R_CAP';continue
        sig=json.dumps([c['source_key'],c['key_value'],c['key_scope']],sort_keys=True)
        if sig in seen:c['status']='R_DUP';continue
        c['status']='SELECTED';seen.add(sig);counts[c['source_key']]=counts.get(c['source_key'],0)+1
        m=MEASURANDS[i]
        assert not any(re.search(r'(?<![a-z\-])'+re.escape(a),m.lower()) for g in c['key_scope'] for a in g)
        assert not any(re.search(r'(?<![\d.])'+re.escape(v)+r'(?![\d]|\.\d)',m) for v in c['key_value'])
        ident=hashlib.sha256((c['url']+'\n'+c['sentence']).encode()).hexdigest()[:8]
        items.append(dict(id='A3-'+ident,stratum='MAIN',measurand=m,**c))
    assert len(items)==30 and len({x['id'] for x in items})==30
    assert set(sources[k]['url'] for k in sources).isdisjoint(M.SOURCES.values())
    assert all(not(shingles(x['sentence'])&old_sh) for x in items)
    (P/'candidates.json').write_text(json.dumps({'seed':20261202,'candidates':cs},indent=2)+'\n')
    (P/'items.json').write_text(json.dumps({'items':items},indent=2)+'\n')
    (P/'EXCLUSION_CHECK.json').write_text(json.dumps({'original_pr99_sha':'49d9cc738892b692a7af14f3b8c88338fc545520','n':30,'per_source':counts,'prior_sources':M.SOURCES,'source_url_overlap':[],'selected_8_token_overlap_with_prior_artifacts':[],'prior_artifacts':[str(f.relative_to(P)) for f in sorted((P/'exclusion').glob('*'))],'limits':'Disjoint from saved #97/#98/#99 items/dev artifacts and source pool, not a guarantee against model pretraining exposure.'},indent=2)+'\n')
    print('Built 30 source-disjoint held-out entries; no reader or scorer invoked.')
if __name__=='__main__':main()
