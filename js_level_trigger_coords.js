(function(){
  var t=document.querySelector('[data-slot=select-trigger]');
  if(!t) return null;
  var r=t.getBoundingClientRect();
  return {x:r.x+r.width/2, y:r.y+r.height/2, txt:(t.textContent||'').trim()};
})()
