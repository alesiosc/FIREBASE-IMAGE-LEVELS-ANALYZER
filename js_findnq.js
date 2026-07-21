(function(){
  var dlg=document.querySelector('[role=dialog]');
  if(!dlg) return 'NO_DIALOG';
  var all=[].slice.call(dlg.querySelectorAll('*'));
  var matches=all.filter(function(e){
    var t=(e.textContent||'').trim();
    return t.indexOf('NQU2026')>=0 && t.indexOf('Sep')>=0;
  });
  if(!matches.length) return 'NO_NQ';
  matches.sort(function(a,b){ return (a.textContent||'').length - (b.textContent||'').length; });
  var el=matches[0];
  function rp(node){ for(var k in node){ if(k.indexOf('__reactProps')===0) return node[k]; } return null; }
  function info(node){
    var p=rp(node);
    var r=node.getBoundingClientRect();
    return {tag:node.tagName, cls:(node.className||'').toString().slice(0,70),
            role:node.getAttribute&&node.getAttribute('role'),
            onClick:!!(p&&p.onClick),
            x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2),
            w:Math.round(r.width), h:Math.round(r.height)};
  }
  var chain=[], n=el;
  for(var i=0;i<7 && n && n!==dlg;i++){ chain.push(info(n)); n=n.parentElement; }
  return JSON.stringify({matchText:(el.textContent||'').trim().slice(0,60), found:info(el), chain:chain});
})()
