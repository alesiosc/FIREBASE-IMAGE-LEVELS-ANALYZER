(function(){
  var dlg=document.querySelector('[role=dialog]');
  if(!dlg) return 'NO_DIALOG';
  var all=[].slice.call(dlg.querySelectorAll('*'));
  var matches=all.filter(function(e){return (e.textContent||'').trim().indexOf('NQU2026')>=0;});
  matches.sort(function(a,b){return (a.textContent||'').length-(b.textContent||'').length;});
  var el=matches[0];
  function rp(node){ for(var k in node){ if(k.indexOf('__reactProps')===0) return node[k]; } return null; }
  function handlers(node){ var p=rp(node); if(!p) return []; return Object.keys(p).filter(function(k){ return /^on/i.test(k); }); }
  function oh(node){ var r=node.getBoundingClientRect(); return {tag:node.tagName, cls:(node.className||'').toString().slice(0,55), h:handlers(node), x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2), hgt:Math.round(r.height)}; }
  var chain=[]; var n=el;
  for(var i=0;i<8 && n && n!==dlg;i++){ chain.push(oh(n)); n=n.parentElement; }
  return JSON.stringify({matchOuter:el.outerHTML.slice(0,500), chain:chain});
})()
