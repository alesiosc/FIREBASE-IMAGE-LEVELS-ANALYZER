(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function combos(){ return [].slice.call(document.querySelectorAll('[role=combobox]')); }
  function lvTrigger(){
    return combos().find(function(x){ return !/Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  }
  var t = lvTrigger();
  if(!t) return JSON.stringify({err:'NO_LV_TRIGGER', combos: combos().map(function(c){ return c.textContent.trim(); })});
  t.click(); await sleep(500);
  var opts = [].slice.call(document.querySelectorAll('[role=option],[data-slot=select-item]')).map(function(x){ return x.textContent.trim(); });
  return JSON.stringify({lvText: t.textContent.trim(), opts: opts});
})()
