const fs=require('fs'),path=require('path');
const original=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
const math=original.split('<script id="math">')[1].split('</script>')[0].replace('const W=23,H=13,N=W*H,A=6*W','const N=W*H,A=Math.floor(H/2)*W').replace('random()<.079','random()<extra');
const policy=fs.readFileSync(path.join(__dirname,'policy.js'),'utf8');
module.exports={math,policy,lab:(W,H,extra,fn,options)=>new Function('W','H','extra','options',math+'\n'+policy+'\nreturn ('+fn.toString()+')(options)')(W,H,extra,options)};
