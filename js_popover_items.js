(function(){
  var pc=document.querySelector('[data-slot=popover-content]');
  if(!pc) return 'NO_POPOVER';
  var items=[].concat([].slice.call(pc.querySelectorAll('*'))).filter(function(e){return e.children.length<=1 && /^[\s]*(ES|NQ|SPX|QQQ|SPY|YM|RTY|MES|MNQ|MYM)[\s]*$/.test((e.textContent||''));});
  return JSON.stringify(items.map(function(e){var r=e.getBoundingClientRect();return {t:(e.textContent||'').trim(),x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2)};}));
})()
