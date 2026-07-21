(function(){
  var spans=[].concat([].slice.call(document.querySelectorAll('span.text-sm.font-medium'))).filter(function(s){return (s.textContent||'').trim()==='ESU2026';});
  return JSON.stringify(spans.map(function(s){var r=s.getBoundingClientRect();return {x:r.x+r.width/2, y:r.y+r.height/2};}));
})()
