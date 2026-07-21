(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function lvTrigger(){
    return [].slice.call(document.querySelectorAll('[role=combobox],[data-slot=select-trigger]'))
      .find(function(x){ return /Gamma Levels EOD|Blindspots/.test(x.textContent||''); });
  }
  function option(opt){
    return [].slice.call(document.querySelectorAll('[role=option],[data-slot=select-item]'))
      .find(function(x){ return (x.textContent||'').trim() === opt; });
  }
  function searchBtn(){
    return [].slice.call(document.querySelectorAll('button'))
      .find(function(x){ return (x.textContent||'').trim() === 'Search'; });
  }
  var opt = window.__OPT__ || 'Gamma Levels EOD';
  document.dispatchEvent(new KeyboardEvent('keydown', {key:'Escape', bubbles:true}));
  await sleep(300);
  var t = lvTrigger();
  if(!t) return JSON.stringify({err:'NO_LV_TRIGGER'});
  t.click(); await sleep(500);
  var o = option(opt);
  if(!o) return JSON.stringify({err:'NO_OPTION:'+opt, opts:[].slice.call(document.querySelectorAll('[role=option],[data-slot=select-item]')).map(function(x){return x.textContent.trim();})});
  o.click(); await sleep(500);
  var b = searchBtn();
  if(!b) return JSON.stringify({err:'NO_SEARCH_BTN'});
  b.click();
  var pre = '';
  for(var i=0;i<14;i++){
    await sleep(500);
    pre = (document.querySelector('pre')||{}).textContent || '';
    if(pre && pre.length > 50) break;
  }
  return JSON.stringify({opt: opt, preLen: pre.length, pre: pre});
})()
