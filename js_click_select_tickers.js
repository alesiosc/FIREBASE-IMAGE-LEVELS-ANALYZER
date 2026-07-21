(function(){
  var s=[].concat([].slice.call(document.querySelectorAll('span.text-muted-foreground'))).find(function(x){return (x.textContent||'').trim()==='Select Tickers';});
  if(!s) return 'NO_SPAN';
  var r=s.getBoundingClientRect();
  return {x:r.x+r.width/2, y:r.y+r.height/2};
})()
