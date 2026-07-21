(function(){
  var c = [].slice.call(document.querySelectorAll('[role=combobox]'))
    .find(function(x){ return /Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  if(!c) return 'NO_TICKER_COMBO';
  c.click();
  return 'OPENED:' + c.textContent.trim();
})()
