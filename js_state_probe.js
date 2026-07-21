(function(){
  var combos = [].slice.call(document.querySelectorAll('[role=combobox]'))
    .map(function(x){ return x.textContent.trim(); });
  var header = [].slice.call(document.querySelectorAll('span'))
    .filter(function(s){ return (s.textContent||'').match(/^(ESU2026|NQU2026|QQQ|SPX|SPY)$/); })
    .map(function(s){ return s.textContent.trim(); });
  return JSON.stringify({url: location.href, combos: combos, headerMatches: header});
})()
