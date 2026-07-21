(function(){
  var all=[].slice.call(document.querySelectorAll('*'));
  var el=all.find(function(e){return (e.textContent||'').includes('NQU2026');});
  if(!el) return 'NO_EL';
  var node=el;
  while(node && node.parentElement && (node.parentElement.textContent||'').trim().length <= (node.textContent||'').trim().length+5){
    node=node.parentElement;
  }
  var row=node.parentElement||node;
  var rr=row.getBoundingClientRect();
  return JSON.stringify({self:{x:Math.round(el.getBoundingClientRect().x+el.getBoundingClientRect().width/2),y:Math.round(el.getBoundingClientRect().y+el.getBoundingClientRect().height/2)}, row:{x:Math.round(rr.x+rr.width/2),y:Math.round(rr.y+rr.height/2),h:Math.round(rr.height),tag:row.tagName,cls:(row.className||'').toString().slice(0,40)}});
})()
