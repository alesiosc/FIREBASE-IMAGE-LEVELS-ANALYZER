(function(){
  var c=[].concat([].slice.call(document.querySelectorAll('[role=combobox]'))).find(function(x){return (x.textContent||'').trim()==='Select Tickers';});
  if(!c) return 'NO_COMBO';
  c.click();
  return 'clicked';
})()
