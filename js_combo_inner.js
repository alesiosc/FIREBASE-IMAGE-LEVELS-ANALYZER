(function(){
  var c = [].slice.call(document.querySelectorAll('[role=combobox]'))
    .find(function(x){ return /Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  if(!c) return JSON.stringify({err:'NO_COMBO'});
  return JSON.stringify({text: c.textContent.trim(), html: c.innerHTML.slice(0,1200)});
})()
