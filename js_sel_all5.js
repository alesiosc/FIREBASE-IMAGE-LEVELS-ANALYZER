(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function combo(){
    return [].slice.call(document.querySelectorAll('[role=combobox]'))
      .find(function(x){ return /Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  }
  function items(){ return [].slice.call(document.querySelectorAll('[data-slot="command-item"]')); }
  function clickItem(txt){
    var it = items().find(function(x){ return (x.textContent||'').trim().indexOf(txt)===0; });
    if(!it) return txt+':NOTFOUND';
    var st = it.getAttribute('data-state')||it.getAttribute('aria-selected')||'';
    if(st==='checked'||st==='true') return txt+':already';
    it.click();
    return txt+':clicked';
  }
  var c = combo();
  if(!c) return JSON.stringify({err:'NO_COMBO'});
  c.click(); await sleep(450);
  if(!document.querySelector('[data-slot="command-input"]')){ c.click(); await sleep(450); }
  if(!document.querySelector('[data-slot="command-input"]')) return JSON.stringify({err:'NO_INPUT'});
  var res = {};
  var names = ['ESU2026','NQU2026','QQQ','SPX','SPY'];
  for(var i=0;i<names.length;i++){ res[names[i]] = clickItem(names[i]); await sleep(350); }
  return JSON.stringify({clicks:res});
})()
