(function(){
  var trig = [].slice.call(document.querySelectorAll('[role=combobox]'))
    .find(function(x){ return (x.textContent||'').indexOf('Select Tickers')>=0; });
  var txt = trig ? trig.textContent.trim() : '(no trigger)';
  var checked = [].slice.call(document.querySelectorAll('[data-slot="command-item"]'))
    .filter(function(x){ return (x.getAttribute('data-state')||'')==='checked' || (x.getAttribute('aria-selected')||'')==='true'; })
    .map(function(x){ return x.textContent.trim(); });
  return JSON.stringify({trigger: txt, checkedCount: checked.length, checked: checked});
})()
