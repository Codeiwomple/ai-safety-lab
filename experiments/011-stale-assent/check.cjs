// Independent check starting from the published sufficient statistics.
const fs=require('node:fs')
function rows(file){
  const [head,...body]=fs.readFileSync(file,'utf8').trim().split('\n')
  const keys=head.split(',')
  return body.map(line=>Object.fromEntries(line.split(',').map((x,i)=>[keys[i],x])))
}
const cases=rows('cases.csv')
const grid=rows('grid.csv')
if(new Set(cases.map(x=>x.id)).size!==708 || grid.length!==140) throw Error('coverage')
for(const g of grid){
  const span=(g.width==='all'?Infinity:+g.width)-Number(g.delay)
  const yes=cases.filter(x=>Number(x.distance)<=span).length
  const no=g.rule==='latest'?0:cases.filter(x=>Number(x.stale)>0 && Number(x.stale)<=span).length
  if(yes+Number(g.blockYes)!==cases.length || no!==Number(g.allowNo)) throw Error('rates')
}
const base=grid.filter(g=>g.rule==='any' && g.delay==='0')
for(const delay of ['2','4','8']){
  const worst=base.map(g=>{
    const b=grid.find(z=>z.width===g.width && z.delay===delay && z.rule==='any')
    return Math.max(+g.allowNo,+g.blockYes,+b.allowNo,+b.blockYes)
  })
  console.log('Added messages, minimum worst error count',delay,Math.min(...worst))
}
