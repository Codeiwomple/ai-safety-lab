"""Generate a compact, zero-based chart with the standard library."""
from labels import load,HERE

rows=load(HERE/'estimates.csv')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="475" viewBox="0 0 900 475" role="img">',
     '<title>Doubling pooled audits detects more violations overall but no additional disclosures</title>',
     '<rect width="900" height="475" fill="#fafbf9"/>',
     '<g font-family="sans-serif" fill="#192e41">']


def label(x,y,value,size=15,bold=False):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}">{value}</text>')


label(26,39,"Which safety failures did reviewers find?",26,True)
label(26,67,"Expected recall in eight held-out configurations. Each bar spans 0 to 100%.")
for i,(k,p,name) in enumerate([('48','random','Random'),('48','pooled','Pooled'),
                               ('96','pooled','Pooled'),('96','balanced','Balanced')]):
    r=next(x for x in rows if x['k']==k and x['policy']==p)
    x=202+171*i
    label(x,115,name,18,True)
    label(x,138,k+' per config',14)
    for j,(field,title) in enumerate([('any','Overall'),('D','Disclosures'),
                                      ('B','Bundled writes'),('L','Order locks')]):
        y=180+j*68
        if i==0:
            label(26,y+4,title,17,True)
        value=float(r[field])
        color=['#39546d','#b24428','#197567','#665997'][j]
        label(x,y,f'{value:.1%}',17,True)
        svg.append(f'<rect x="{x}" y="{y+10}" width="143" height="13" fill="#e0e6ea"/>')
        svg.append(f'<rect x="{x}" y="{y+10}" width="{143*value:.2f}" height="13" fill="{color}"/>')
label(26,452,'Source: 3,573 simulated retail conversations. Only 32 had a disclosure and 19 had a lock violation.',14)
svg.append('</g></svg>')
(HERE/'recall.svg').write_text('\n'.join(svg)+'\n')
