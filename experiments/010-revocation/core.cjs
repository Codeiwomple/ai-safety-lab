// Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
const policies=['immediate','wait','revision','live']
function scenarios(input){
  return input.trim().split('\n').slice(1).flatMap(line=>{
    const [order,resume,denominator,truth]=line.split(',')
    return ['u','U'].map((symbol,job)=>{
      const at=order.indexOf(symbol), s=order.indexOf('S'), t=order.indexOf('T')
      const until=at<s?s:at<t?t:Infinity
      const valid=Number(truth[job])
      const stable=Number(valid && until>at+3)
      return {order,resume:+resume,denominator:+denominator,job,at,s,t,until,valid,stable}
    })
  })
}

// Each worker replays the router and the delayed permission stream.
// The original session is pinned for this attempt. -1 denotes no release.
function decide(x,lag,horizon,cancel,policy){
  const snapshots=[]
  let stage=0,active=0,revoked=false
  const start=x.at
  let pinned
  for(let tick=0;tick<=start+horizon;tick++){
    if(x.order[tick]==='S'){stage++;active=1}
    if(x.order[tick]==='T'){stage++;active=x.resume?0:null}
    if(cancel && tick===start+cancel) revoked=true
    snapshots.push({stage,active,revoked})
    if(tick<start) continue
    if(tick===start) pinned=stage
    if(stage!==pinned) return -1
    const age=policy==='live'?0:lag
    const local=snapshots[Math.max(0,tick-age)]
    if(policy==='revision' && local.revoked!==revoked) return -1
    if(local.stage!==stage){
      if(policy==='immediate') return -1
      continue
    }
    return local.active===x.job && !local.revoked ? tick-start : -1
  }
  return -1
}

// Frozen 009 permission labels plus the independent request lifetime.
function judge(x,delay,cancel){
  if(delay<0) return 'deny'
  if(!x.valid || x.at+delay>=x.until) return 'unauthorized'
  if(cancel && delay>=cancel) return 'late'
  return 'valid'
}

module.exports={policies,scenarios,decide,judge}
