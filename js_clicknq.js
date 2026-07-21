(function(){
  var dlg=document.querySelector('[role=dialog]');
  if(!dlg) return 'NO_DIALOG';
  var all=[].slice.call(dlg.querySelectorAll('*'));
  function rp(node){ for(var k in node){ if(k.indexOf('__reactProps')===0) return node[k]; } return null; }
  var btn=all.find(function(e){
    if(e.tagName!=='BUTTON') return false;
    if((e.textContent||'').indexOf('NQU2026')<0) return false;
    var p=rp(e);
    return !!(p && p.onClick);
  });
  if(!btn) return 'NO_BTN';
  btn.click();
  return 'CLICKED_BTN';
})()
