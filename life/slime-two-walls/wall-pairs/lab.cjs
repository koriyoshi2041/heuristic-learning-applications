const {math,policy}=require('../change-study/common.cjs'),fs=require('fs'),path=require('path');
const cut=fs.readFileSync(path.join(__dirname,'cut.js'),'utf8');
function lab(W,H,extra,fn,options){return new Function('W','H','extra','options',math+'\n'+policy+'\n'+cut+'\nreturn ('+fn.toString()+')(options)')(W,H,extra,options)}
module.exports={lab,code:math+'\n'+policy+'\n'+cut}
