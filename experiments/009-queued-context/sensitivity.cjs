// Exploratory stale-grant replay. Delays count intervening events.
const {replay}=require('./queue.cjs')
const fs=require('node:fs')
const rows=replay()
const lines=['delay,guard,cross,same,missed']
for(const delay of [0,1,2,3]) for(const guard of ['replica','owner','version']){
  let cross=0,same=0,missed=0
  for(const x of rows){
    const o=x.order
    for(const [job,use] of ['u','U'].entries()){
      const at=o.indexOf(use)
      const version=t=>Number(o.indexOf('S')<t)+Number(o.indexOf('T')<t)
      const live=version(at), local=version(at-delay)
      const authorized=local===2 ? x.resume && job===0 : job===local
      const ownerOK=job===live%2
      const pass=authorized && (guard==='replica'||(guard==='owner'?ownerOK:local===live))
      if(pass && !Number(x.truth[job])){
        if(ownerOK) same++
        else cross++
      }
      if(!pass && Number(x.truth[job])) missed++
      if(delay===0 && Number(pass)!==Number(x.grant[job])) throw Error('zero delay')
    }
  }
  if(guard==='version' && cross+same) throw Error('version check')
  lines.push([delay,guard,cross,same,missed].join(','))
}
fs.writeFileSync('lag.csv',lines.join('\n')+'\n')

// Expected extra violations per scenario for account vs enqueue.
const out=['scheduler,noResumeDelta,resumeDelta,equalAt']
for(const mode of ['uniform','enabled']){
  function extra(m){
    let total=0
    for(const x of rows.filter(r=>r.resume===m)){
      const w=mode==='uniform'?2/rows.length:1/x.denominator
      for(const i of [0,1]) if(!Number(x.truth[i]))
        total+=w*(Number(x.account[i])-Number(x.enqueue[i]))
    }
    return total
  }
  const a=extra(0),b=extra(1)
  out.push([mode,a,b,a/(a-b)].join(','))
}
fs.writeFileSync('crossovers.csv',out.join('\n')+'\n')
