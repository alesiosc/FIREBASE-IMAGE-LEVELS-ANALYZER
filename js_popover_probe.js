(function(){
  var pc=document.querySelector('[data-slot=popover-content]');
  if(!pc) return 'NO_POPOVER';
  var inp=pc.querySelector('input');
  var opts=[].slice.call(pc.querySelectorAll('*')).filter(function(e){return e.children.length<=1 && /^[\s]*(ES|NQ|SPX|QQQ|SPY|YM|RTY|MES|MNQ|MYM)[\s]*$/.test((e.textContent||''));}).map(function(e){var r=e.getBoundingClientRect();return {t:(e.textContent||'').trim(),x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2)};});
  return JSON.stringify({inputPh: inp?inp.placeholder:null, inputVal: inp?inp.value:null, opts:opts.slice(0,40), html:pc.innerHTML.slice(0,200)});
})()
