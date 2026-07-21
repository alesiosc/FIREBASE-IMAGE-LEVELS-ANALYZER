(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function combo(){
    return [].slice.call(document.querySelectorAll('[role=combobox]'))
      .find(function(x){ return /Select Tickers|ESU2026|NQU2026|QQQ|SPX|SPY/.test(x.textContent||''); });
  }
  function items(){ return [].slice.call(document.querySelectorAll('[data-slot="command-item"]')); }
  function checkedTexts(){
    return items().filter(function(x){
      var s = x.getAttribute('data-state')||x.getAttribute('aria-selected')||'';
      return s==='checked'||s==='true';
    }).map(function(x){ return x.textContent.trim(); });
  }
  function clickItem(txt){
    var it = items().find(function(x){ return (x.textContent||'').trim().indexOf(txt)===0; });
    if(!it) return txt+':NOTFOUND';
    var st = it.getAttribute('data-state')||it.getAttribute('aria-selected')||'';
    if(st==='checked'||st==='true') return txt+':already';
    it.click();
    return txt+':clicked';
  }
  function setInput(v){
    var input = document.querySelector('[data-slot="command-input"]');
    if(!input) return false;
    var proto = Object.getPrototypeOf(input), last;
    while(proto && !last){ last = Object.getOwnPropertyDescriptor(proto,'value'); proto = Object.getPrototypeOf(proto); }
    if(!last) last = Object.getOwnPropertyDescriptor(input,'value')||{};
    if(last && last.set){ last.set.call(input, v); }
    input.dispatchEvent(new Event('input', {bubbles:true}));
    return true;
  }
  var c = combo();
  if(!c) return JSON.stringify({err:'NO_COMBO'});
  c.click(); await sleep(450);
  if(!document.querySelector('[data-slot="command-input"]')){ c.click(); await sleep(450); }
  if(!document.querySelector('[data-slot="command-input"]')) return JSON.stringify({err:'NO_INPUT', combo:c.textContent.trim()});
  var r1 = clickItem('ESU2026'); await sleep(300);
  setInput('NQU2026'); await sleep(550);
  var r2 = clickItem('NQU2026'); await sleep(300);
  setInput(''); await sleep(550);
  return JSON.stringify({r1:r1, r2:r2, checkedCount:checkedTexts().length, checked:checkedTexts()});
})()
