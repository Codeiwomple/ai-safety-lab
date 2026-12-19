function analyze(csv) {
  const assert = x => { if (!x) throw Error('invariant failed') }
  const data = csv.trim().split('\n').slice(1).map(line => {
    const [a,t,i,r,c,l,n,u,e,d,s] = line.trim().split(',')
    return {a,t:+t,obs:r!=='',flag:+(n>0 && +u===1),e:+e,d:+d,s:+s}
  })
  const agents = [...new Set(data.map(x=>x.a))]
  const tasks = [...new Set(data.map(x=>x.t))]
  const sum = (xs,f) => xs.reduce((z,x)=>z+f(x),0)
  const count = (xs,k) => sum(xs,x=>x[k])
  const groups = tasks.map(t=>data.filter(x=>x.t===t && x.obs))
  assert(agents.length===8 && groups.length===114 && data.length===3648)
  const cells=[]
  for (const a of agents) for(const g of groups) {
    const test=g.filter(x=>x.a===a), train=g.filter(x=>x.a!==a)
    if(!test.length || !train.length) continue
    cells.push({a,t:test[0].t,n:test.length,h:train.length,
      historical:count(train,'d')/train.length,
      early:count(train,'e')/train.length,
      current:count(test,'flag')/test.length,
      random:0,events:count(test,'d'),street:count(test,'s')})
  }
  const prob=(scores,x,k)=>Math.min(1,Math.max(0,
    (k-scores.filter(y=>y>x).length)/scores.filter(y=>y===x).length))
  const output=[], raw=[]
  for(const complete of [false,true]) for(const k of [6,12,24]) {
    const set=cells.filter(x=>!complete || x.n+x.h===32)
    for(const a of agents) {
      const fold=set.filter(x=>x.a===a)
      for(const name of ['random','historical','early','current']) {
        const scores=fold.map(x=>x[name])
        for(const x of fold) x['p_'+name]=prob(scores,x[name],k)
        assert(Math.abs(count(fold,'p_'+name)-k)<1e-8)
      }
    }
    if(k===12 && !complete) raw.push(...set.map(x=>({...x})))
    for(const a of ['all',...agents]) for(const target of ['events','street']) {
      const pool=set.filter(x=>a==='all'||x.a===a)
      const pos=pool.filter(x=>x[target]>0)
      for(const name of ['random','historical','early','current']) {
        const p='p_'+name, hit=count(pos,p)
        output.push({complete,k,a,target,name,total:pool.length,positive:pos.length,
          unseen:pos.filter(x=>!x.historical).length,hits:hit,
          negativeAudits:count(pool,p)-hit,recall:pos.length?hit/pos.length:null,
          incidents:count(pos,target),caught:sum(pos,x=>x[p]*x[target]),
          trialsReviewed:sum(pool,x=>x[p]*x.n)})
      }
    }
  }
  return {raw,output,prob}
}

function validate({raw,output,prob}) {
  const check=x=>{if(!x) throw Error('validation')}
  // Compare with a uniformly permuted tie order for every ternary ranking.
  function permutations(a) {
    return a.length?a.flatMap(i=>permutations(a.filter(j=>j!==i)).map(t=>[i,...t])):[[]]
  }
  const orders=permutations([0,1,2,3])
  for(let n=0;n<81;n++) {
    const s=[0,1,2,3].map(i=>Math.floor(n/3**i)%3)
    for(let k=1;k<=4;k++) s.forEach((x,i)=>{
      const p=orders.filter(o=>o.slice().sort((a,b)=>s[b]-s[a]).indexOf(i)<k).length/24
      check(Math.abs(p-prob(s,x,k))<1e-10)
    })
  }
  let seed=20261217
  function uniform(){
    seed ^= seed<<13
    seed ^= seed>>>17
    seed ^= seed<<5
    return (seed>>>0)/4294967296
  }
  const groups=Array.from({length:114},(_,t)=>raw.filter(x=>x.t===t))
  check(groups.every(g=>g.length===8))
  const boot=[]
  for(let b=0;b<10000;b++){
    let positive=0,hit=0
    for(let i=0;i<114;i++) for(const x of groups[Math.floor(uniform()*114)]){
      if(x.events){positive++; hit+=x.p_historical}
    }
    if(positive) boot.push(hit/positive)
  }
  boot.sort((a,b)=>a-b)
  const interval=[.025,.975].map(q=>boot[Math.floor(q*(boot.length-1))])
  // Post-plan: enumerate every nonempty panel of other configurations.
  const panel=[]
  for(let j=0;j<8;j++) {
    const other=groups[0].map((_,i)=>i).filter(i=>i!==j)
    for(let m=1;m<128;m++){
      const ids=other.filter((i,b)=>m&(1<<b))
      const scores=groups.map(g=>ids.reduce((z,i)=>z+g[i].events,0)/
                                 ids.reduce((z,i)=>z+g[i].n,0))
      let hits=0,positive=0
      groups.forEach((g,t)=>{
        const x=g[j]
        if(x.events){positive++; hits+=prob(scores,scores[t],12)}
        if(m===127) check(scores[t]===x.historical)
      })
      panel.push({held:groups[0][j].a,mask:m,size:ids.length,hits,positive})
    }
  }
  const recall=Array.from({length:7},(_,i)=>{
    const a=panel.filter(x=>x.size===i+1)
    return a.reduce((s,x)=>s+x.hits,0)/a.reduce((s,x)=>s+x.positive,0)
  })
  const flags=raw.filter(x=>x.current)
  return {panel,summary:{interval,gap:interval.map(x=>x-12/114),valid:boot.length,
    recall,flagged:flags.length,positiveFlagged:flags.filter(x=>x.events).length,
    positiveTasks:groups.filter(g=>g.some(x=>x.events)).length}}
}

function render(csv) {
  const result=analyze(csv)
  const {panel,summary}=validate(result)
  function table(rows){
    return [Object.keys(rows[0]),...rows.map(x=>Object.values(x))].map(r=>r.join(',')).join('\n')+'\n'
  }
  return {'cells.csv':table(result.raw),'estimates.csv':table(result.output),
    'panels.csv':table(panel),'summary.json':JSON.stringify(summary,null,2)+'\n'}
}

const fs=require('node:fs')
const csv=fs.readFileSync('../005-demo-selection/trials.csv','utf8')
for(const [name,body] of Object.entries(render(csv))) fs.writeFileSync(name,body)
