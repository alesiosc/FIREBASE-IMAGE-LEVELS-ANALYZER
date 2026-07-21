(function(){
  var c=[].concat([].slice.call(document.querySelectorAll('[role=combobox]'))).find(function(x){return (x.textContent||'').trim()==='__TEXT__';});
  if(!c) return null;
  var r=c.getBoundingClientRect();
  return {x:r.x+r.width/2, y:r.y+r.height/2, txt:(c.textContent||'').trim()};
})()
