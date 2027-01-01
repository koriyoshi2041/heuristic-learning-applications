const solve=require('./solver.js'),jobs=require('./jobs.json'),fs=require('node:fs')
let plans={},rows=['case,kerf_32,sheets,width,height,area,cuts,travel,thin,states']
for(let i of [4,3,5])for(let [key,v] of Object.entries(jobs)){
 let kerf=i/32,b=solve({...v,stock:{...v.stock,kerf}})
 if(i===4)plans[key]=b
 let thin=b.plans.flatMap(p=>p.cuts).filter(p=>p.kerf_used<kerf).length
 rows.push([key,i,b.plans.length,...b.largest.slice(2),b.area,b.cuts,b.travel,thin,b.states].join(','))
}
fs.writeFileSync('plans.json',JSON.stringify(plans,null,2))
fs.writeFileSync('results.csv',rows.join('\n')+'\n')
console.log(rows.join('\n'))
