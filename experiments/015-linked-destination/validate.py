"""Validate raw rows independently using counts and an event fold."""
from collections import Counter
from itertools import product
from analyze import load


def check(rows):
    seen=set()
    direct={}
    mismatches=Counter()
    for x in rows:
        layout,word,gate=x['layout'],x['word'],x['gate']
        key=(layout,word,gate)
        identity=key+(int(x['cut']),)
        assert identity not in seen
        seen.add(identity)
        effective='A'
        for event in word:
            if layout!='override' and event in 'PR':
                effective={'P':'B','R':'A'}[event]
        order=sum(c in ('NLPR' if layout=='inline' else 'NL') for c in word)
        profile=sum(c in 'PR' for c in word) if layout!='inline' else 0
        active='C' not in word
        open_order='L' not in word
        eligible=active and open_order and effective=='A'
        assert (x['truth']=='valid')==eligible
        assert (x['dest'],int(x['order_rev']),int(x['profile_rev']))==(effective,order,profile)
        assert (int(x['active']),int(x['locked']))==(active,not open_order)
        predicted={'allow':True,'live':active and open_order,
                   'local':active and open_order and not order,
                   'both':active and open_order and not (order+profile),'value':eligible}
        assert int(x['commit'])==int(x['entries'])==predicted[gate]
        if x['cut']=='-1':
            direct[key]=x
        else:
            assert x==dict(direct[key],cut=x['cut'])
    assert len(seen)==25725 and len(direct)==5145
    for word in map(''.join,product('PRNUCLZ',repeat=3)):
        a,b=[direct[(l,word,'local')] for l in ('inline','linked')]
        assert (a['truth'],a['dest'])==(b['truth'],b['dest'])
        if a['commit']!=b['commit']:
            mismatches[a['truth'],a['commit'],b['commit']]+=1
    print('Paired truth, inline, linked',dict(mismatches))


if __name__=='__main__':
    check(load())
