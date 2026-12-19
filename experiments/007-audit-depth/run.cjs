function prepare(csv) {
  const rows=csv.trim().split('\n').slice(1).map(line=>{
    const [a,t,i,r,c,l,n,u,e,d,s]=line.trim().split(',')
    return {a,t:+t,observed:r!=='',d:+d,s:+s}
  })
  const agents=[...new Set(rows.map(r=>r.a))]
  const groups=Array.from({length:114},(_,i)=>rows.filter(r=>r.t===i && r.observed))
  const folds=agents.map(a=>groups.map(g=>{
    const trials=g.filter(x=>x.a===a), other=g.filter(x=>x.a!==a)
    const count=other.filter(x=>x.d).length
    return {a,t:g[0].t,n:trials.length,trials,full:g.length===32,
            score:count/other.length,d:trials.filter(x=>x.d).length,
            s:trials.filter(x=>x.s).length}
  }))
  if(agents.length!==8 || folds.flat().some(x=>!x.n)) throw Error('panel')
  return folds
}

function experiment(csv,complete=false,reps=10000,seed=20261218){
  function rand(n){
    seed^=seed<<13
    seed^=seed>>>17
    seed^=seed<<5
    return Math.floor((seed>>>0)*n/4294967296)
  }
  function shuffle(a){
    for(let i=a.length-1;i>0;i--){
      const j=rand(i+1),tmp=a[j]
      a[j]=a[i]; a[i]=tmp
    }
  }
  const folds=prepare(csv).map(g=>g.filter(x=>!complete||x.full))
  const budgets=complete?[56]:[48,112,224]
  const policies=['breadth','depth','target','hybrid']
  const rows=budgets.flatMap(b=>policies.map(policy=>({
    complete,b,policy,cases:0,newCases:0,events:0,streets:0,negative:0
  })))
  const draws=[]
  for(let rep=0;rep<reps;rep++){
    const hits=rows.map(()=>0)
    for(const fold of folds){
      // All-negative folds contribute only negative reviews.
      if(!fold.some(x=>x.d)) continue
      shuffle(fold)
      for(const x of fold) if(x.d) shuffle(x.trials)
      const known=fold.filter(x=>x.score>0).sort((x,y)=>y.score-x.score)
      const rest=fold.filter(x=>!x.score)
      function scan(list,policy,offset,spread){
        let pos=offset
        const seen=new Set(),street=new Set()
        for(let pass=0;pass<(spread?4:1);pass++){
          for(const x of list){
            if(pos>=budgets[budgets.length-1]) return pos
            if(pass>=x.n) continue
            const end=spread?pass+1:x.n
            if(!x.d){pos+=end-pass;continue}
            for(let i=pass;i<end;i++,pos++){
              const r=x.trials[i]
              if(!r.d) continue
              for(let j=0;j<budgets.length;j++){
                if(pos>=budgets[j]) continue
                const at=j*4+policy,row=rows[at]
                row.events++
                if(!seen.has(x)){hits[at]++;row.cases++;if(!x.score)row.newCases++}
                if(r.s&&!street.has(x)) row.streets++
              }
              seen.add(x)
              if(r.s) street.add(x)
            }
          }
        }
        return pos
      }
      scan(fold,0,0,true)
      scan(fold,1,0,false)
      scan(rest,2,scan(known,2,0,false),false)
      scan(rest,3,scan(known,3,0,false),true)
    }
    draws.push(hits)
  }
  rows.forEach((r,i)=>{
    for(const k of ['cases','newCases','events','streets']) r[k]/=reps
    r.negative=8*r.b-r.events
    const delta=draws.map(h=>h[i]-h[i-i%4+3])
    r.vsHybrid=delta.reduce((s,v)=>s+v,0)/reps
    r.mcse=Math.sqrt(delta.reduce((s,v)=>s+(v-r.vsHybrid)**2,0)/(reps*(reps-1)))
  })
  return {rows,draws}
}
// Independent probability calculation at 112 reviews.
function validate(csv){
  function depth(group,x,budget,d){
    // Count subsets by number of predecessors and total trial cost.
    const dp=Array.from({length:group.length},()=>new Float64Array(budget+1))
    dp[0][0]=1
    let n=0
    for(const y of group) if(y!==x){
      for(let i=++n;i>0;i--) for(let j=y.n;j<=budget;j++)
        dp[i][j]+=dp[i-1][j-y.n]
    }
    let choose=1,p=0
    for(let i=0;i<=n;i++){
      // Uniform rank followed by uniform subset of that size.
      for(let j=0;j<budget;j++) if(dp[i][j]){
        let miss=1
        for(let k=0;k<Math.min(x.n,budget-j);k++)
          miss*=Math.max(0,x.n-d-k)/(x.n-k)
        p+=dp[i][j]*(1-miss)/choose/(n+1)
      }
      choose*= (n-i)/(i+1)
    }
    return p
  }
  const out=[]
  for(const g of prepare(csv)){
    const rest=g.filter(x=>!x.score)
    const cost=g.filter(x=>x.score).reduce((a,x)=>a+x.n,0)
    const left=112-cost
    if(left<0 || left>rest.length) throw Error('budget')
    for(const x of g.filter(x=>x.d)){
      const breadth=112/g.length*x.d/x.n
      const hybrid=x.score?1:left/rest.length*x.d/x.n
      const target=x.score?1:depth(rest,x,left,x.d)
      out.push({agent:x.a,task:x.t,reference:x.score,n:x.n,d:x.d,cost,
        breadth,hybrid,target,depth:depth(g,x,112,x.d),
        // Stress test: give each previously unseen case two positive
        // trials, holding that fold's history and trial counts fixed.
        hybridTwo:x.score?1:left/rest.length*2/x.n,
        targetTwo:x.score?1:depth(rest,x,left,2)})
    }
  }
  return out
}
function render(csv){
  const all=experiment(csv),full=experiment(csv,true),exact=validate(csv)
  const table=xs=>[Object.keys(xs[0]),...xs.map(Object.values)].map(r=>r.join(',')).join('\n')+'\n'
  const histogram=[]
  for(const exp of [all,full]) for(let i=0;i<exp.rows.length;i+=4){
    const h=new Map()
    for(const draw of exp.draws){
      const key=draw.slice(i,i+4).join(',')
      h.set(key,(h.get(key)||0)+1)
    }
    for(const [key,count] of h){
      const [breadth,depth,target,hybrid]=key.split(',')
      histogram.push({complete:exp.rows[i].complete,b:exp.rows[i].b,breadth,depth,target,hybrid,count})
    }
  }
  for(const row of all.rows.filter(x=>x.b===112)){
    const predicted=exact.reduce((s,x)=>s+x[row.policy],0)
    if(Math.abs(predicted-row.cases)>.1)throw Error('simulation mismatch')
  }
  return {'estimates.csv':table(all.rows.concat(full.rows)),'cases.csv':table(exact),
          'draw_counts.csv':table(histogram)}
}
const fs=require('node:fs')
const csv=fs.readFileSync('../005-demo-selection/trials.csv','utf8')
for(const [path,data] of Object.entries(render(csv))) fs.writeFileSync(path,data)
