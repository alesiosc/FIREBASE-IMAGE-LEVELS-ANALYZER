(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function combo(){
    return [].slice.call(document.querySelectorAll('[role=combobox]'))
      .find(function(x){ return /Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  }
  function items(){ return [].slice.call(document.querySelectorAll('[data-slot="command-item"]')); }
  function badges(){
    var t = combo();
    return t ? [].slice.call(t.querySelectorAll('[data-slot="badge"]')).map(function(b){ return b.textContent.trim(); }) : [];
  }
  function clickItem(txt){
    var it = items().find(function(x){ return (x.textContent||'').trim().indexOf(txt)===0; });
    if(!it) return txt+':NF';
    it.click();
    return txt+':clicked';
  }
  var c = combo();
  if(!c) return JSON.stringify({err:'NO_COMBO'});
  c.click(); await sleep(400);
  if(!document.querySelector('[data-slot="command-input"]')){ c.click(); await sleep(400); }
  if(!document.querySelector('[data-slot="command-input"]')) return JSON.stringify({err:'NO_INPUT'});
  var names = ['ESU2026','NQU2026','QQQ','SPX','SPY'];
  var log = [];
  for(var i=0;i<names.length;i++){
    var before = badges();
    if(before.indexOf(names[i]) < 0){ clickItem(names[i]); await sleep(700); }
    log.push({t: names[i], badges: badges()});
  }
  return JSON.stringify({log: log, finalBadges: badges()});
})()
