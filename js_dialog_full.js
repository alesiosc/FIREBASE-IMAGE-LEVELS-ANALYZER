(function(){
  var dlg=document.querySelector('[role=dialog]');
  if(!dlg) return 'NO_DIALOG';
  var items=[].slice.call(dlg.querySelectorAll('[cmdk-item], [role=option], [data-value]'));
  function rp(node){ for(var k in node){ if(k.indexOf('__reactProps')===0) return node[k]; } return null; }
  function info(node){
    var p=rp(node); var r=node.getBoundingClientRect();
    return {tag:node.tagName, cls:(node.className||'').toString().slice(0,50),
            cmdk:node.getAttribute('cmdk-item'), role:node.getAttribute('role'),
            dv:node.getAttribute('data-value'),
            handlers:Object.keys(p||{}).filter(function(k){return /^(on|select)/i.test(k);}),
            x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2),
            w:Math.round(r.width), h:Math.round(r.height)};
  }
  var nq=items.filter(function(e){return (e.textContent||'').indexOf('NQU2026')>=0;}).map(info);
  return JSON.stringify({nItems:items.length, nqItems:nq, fullHTML:dlg.innerHTML});
})()
