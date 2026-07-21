(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function combo(){
    return [].slice.call(document.querySelectorAll('[role=combobox]'))
      .find(function(x){ return /Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  }
  function items(){ return [].slice.call(document.querySelectorAll('[data-slot="command-item"]')); }
  function checked(){
    return items().filter(function(x){
      var s = x.getAttribute('data-state')||x.getAttribute('aria-selected')||'';
      return s==='checked'||s==='true';
    }).map(function(x){ return x.textContent.trim(); });
  }
  function clickItem(txt){
    var it = items().find(function(x){ return (x.textContent||'').trim().indexOf(txt)===0; });
    if(!it) return txt+':NF';
    it.click();
    return txt+':ok';
  }
  var c = combo();
  if(!c) return JSON.stringify({err:'NO_COMBO'});
  c.click(); await sleep(400);
  if(!document.querySelector('[data-slot="command-input"]')){ c.click(); await sleep(400); }
  var log = [];
  var names = ['ESU2026','NQU2026','QQQ','SPX','SPY'];
  for(var i=0;i<names.length;i++){
    clickItem(names[i]);
    await sleep(400);
    log.push({after: names[i], checked: checked()});
  }
  return JSON.stringify({log: log});
})()
