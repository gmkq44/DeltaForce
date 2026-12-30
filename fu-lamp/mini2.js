const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const p=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));s.setHeader('Content-Type',p.endsWith('.js')?'text/javascript':p.endsWith('.html')?'text/html':'application/octet-stream');fs.createReadStream(p).on('error',()=>{s.statusCode=404;s.end()}).pipe(s)}).listen(8778);
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const pg=await b.newPage({viewport:{width:900,height:900}});
pg.on('console',m=>console.log(m.text()));pg.on('pageerror',e=>console.log('ERR',e.message));
for(const [n,qs] of [['m2_day','red=1&lit=0'],['m2_night','red=1&lit=1'],['m2_side','red=1&lit=0&c=105,-125,180']]){
await pg.goto(`http://localhost:8778/mini2.html?${qs}`);await pg.waitForFunction('window.done',{timeout:180000});await pg.screenshot({path:n+'.png'});}
await b.close();srv.close();})();
