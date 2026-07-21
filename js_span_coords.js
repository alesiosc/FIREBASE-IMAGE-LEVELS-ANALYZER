(function(){
  var s=[].concat([].slice.call(document.querySelectorAll('span.text-sm.font-medium'))).find(function(x){return (x.textContent||'').trim()==='__TEXT__';});
  if(!s) return null;
  var r=s.getBoundingClientRect();
  return {x:r.x+r.width/2, y:r.y+r.height/2};
})()
