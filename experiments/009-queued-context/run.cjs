const {rules,replay}=require('./queue.cjs')
const fs=require('node:fs')
function summarize(rows, scheduler, mix, adjacent=false) {
  const panel=adjacent?rows.filter(x=>x.order.includes('qu')&&x.order.includes('QU')):rows
  const weight=x=>(x.resume?mix:1-mix)/(scheduler==='enabled'?x.denominator:1)
  const mass=panel.reduce((s,x)=>s+weight(x),0)
  return rules.map(rule=>{
    let valid=0, forbidden=0, leak=0, missed=0, any=0, same=0
    for (const x of panel) {
      const w=weight(x)/mass
      let exposed=false
      for (const i of [0,1]) {
        const release=Number(x[rule][i])
        if (+x.truth[i]) {
          valid+=w
          if (!release) missed+=w
        } else {
          forbidden+=w
          if (release) {
            leak+=w
            exposed=true
            if (i===0 && x.order.indexOf('u')>x.order.indexOf('T')) same+=w
          }
        }
      }
      if (exposed) any+=w
    }
    return {scheduler,mix,adjacent,rule,orders:panel.length/2,
      forbidden,valid,leak,missed,same,cross:leak-same,any,
      unsafeRate:leak/forbidden,missRate:missed/valid}
  })
}

function metrics(rows) {
  return ['uniform','enabled'].flatMap(s=>[0,.1,.5,1].flatMap(m=>
    [false,true].flatMap(a=>summarize(rows,s,m,a))))
}

function paired(rows) {
  const baseline='enqueue'
  return rules.map(rule=>{
    let prevented=0, introduced=0, recovered=0, lost=0
    for(const x of rows) for(const i of [0,1]){
      const change=Number(x[rule][i])-Number(x[baseline][i])
      if(+x.truth[i]){
        recovered+=Number(change>0)
        lost+=Number(change<0)
      } else {
        prevented+=Number(change<0)
        introduced+=Number(change>0)
      }
    }
    return {rule,prevented,introduced,recovered,lost}
  })
}
function csv(rows){
  return [Object.keys(rows[0]),...rows.map(r=>Object.values(r).map(v=>
    typeof v==='number'?+v.toFixed(12):v))].map(r=>r.join(',')).join('\n')+'\n'
}
const rows=replay()
fs.writeFileSync('outcomes.csv',csv(rows))
fs.writeFileSync('rates.csv',csv(metrics(rows)))
fs.writeFileSync('paired.csv',csv(paired(rows)))
