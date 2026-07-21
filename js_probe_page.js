(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  await sleep(2500);
  var combos = [].slice.call(document.querySelectorAll('[role=combobox]')).map(function(c){ return c.textContent.trim(); });
  var btns = [].slice.call(document.querySelectorAll('button')).map(function(b){ return b.textContent.trim(); }).filter(Boolean).slice(0,30);
  return JSON.stringify({
    url: location.href,
    title: document.title,
    comboCount: combos.length,
    combos: combos,
    bodySnippet: (document.body? document.body.innerText||'' : '').slice(0,400),
    buttons: btns
  });
})()
