const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage();
  for (const f of process.argv.slice(2)) {
    await pg.goto('file://' + f); await pg.waitForTimeout(300);
    const r = await pg.evaluate(() => [...document.querySelectorAll('.page')].map((p,i)=>{
      let maxb=0; p.querySelectorAll('.in > *, .in p, .in table, p, .foot').forEach(e=>{}); 
      const foot=p.querySelector('.foot'); const ft=foot?foot.getBoundingClientRect().top:p.getBoundingClientRect().bottom;
      const pt=p.getBoundingClientRect().top;
      let low=0; [...p.children].forEach(c=>{ if(!c.classList.contains('foot')&&!c.classList.contains('ref')&&!c.classList.contains('bar')){ low=Math.max(low,c.getBoundingClientRect().bottom);} });
      return [i+1, Math.round(low-ft), Math.round(p.scrollHeight-p.clientHeight)];}));
    console.log(f.split('/').pop(), JSON.stringify(r.filter(x=>x[1]>-4||x[2]>0)));
  }
  await b.close();
})();
