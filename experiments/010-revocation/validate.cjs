const {policies,scenarios,decide,judge}=require('./core.cjs')
function validate(input){
  const xs=scenarios(input)
  const assert=b=>{if(!b) throw Error('invariant')}
  assert(xs.length===896 && new Set(xs.map(x=>x.order)).size===224)
  let n=0
  for(const x of xs){
    const allowed=x.job===1 ? x.s<x.at && x.at<x.t :
      x.at<x.s || (x.resume===1 && x.at>x.t)
    assert(Number(allowed)===x.valid)
    // Closed form: the earliest usable replica contains the last handoff.
    const last=x.at>x.t?x.t:x.at>x.s?x.s:-Infinity
    for(let lag=0;lag<=3;lag++) for(let h=0;h<=3;h++)
      for(let c=0;c<=3;c++) for(const p of policies){
        const d=p==='live'?0:Math.max(0,last+lag-x.at)
        const limit=p==='immediate'?0:h
        const legalTime=d<=limit && x.at+d<x.until
        const cutoff=c && (p==='revision'||p==='live'?c:c+lag)
        const expected=allowed && legalTime && (!cutoff || d<cutoff) ? d : -1
        const got=decide(x,lag,h,c,p)
        assert(expected===got)
        const outcome=judge(x,got,c)
        assert(outcome!=='unauthorized')
        if(!lag || !h || p!=='wait') assert(outcome!=='late')
        n++
      }
  }
  return n
}
module.exports=validate
