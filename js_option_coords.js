(function(){
  var opt=[].concat([].slice.call(document.querySelectorAll('[role=option]'))).find(function(x){return (x.textContent||'').trim()==='__TEXT__';});
  if(!opt) return null;
  var r=opt.getBoundingClientRect();
  return {x:r.x+r.width/2, y:r.y+r.height/2};
})()
