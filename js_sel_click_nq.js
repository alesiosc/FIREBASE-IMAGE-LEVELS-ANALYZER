(function(){
  var items = [].slice.call(document.querySelectorAll('[data-slot="command-item"]'));
  var t = items.find(function(x){ return (x.textContent||'').trim().indexOf('NQU2026')===0; });
  if(!t) return 'NO_NQ_ITEM';
  t.click();
  return 'CLICKED_NQ';
})()
