(function(){
  var b=[].concat([].slice.call(document.querySelectorAll('button'))).find(function(x){return (x.textContent||'').trim()==='Search';});
  if(!b) return null;
  var r=b.getBoundingClientRect();
  return {x:r.x+r.width/2, y:r.y+r.height/2};
})()
