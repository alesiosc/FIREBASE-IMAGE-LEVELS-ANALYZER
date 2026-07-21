(function(){
  var dlg=document.querySelector('[role=dialog]');
  if(!dlg) return 'NO_DIALOG';
  var opts=[].slice.call(dlg.querySelectorAll('[role=option], button')).map(function(o){var r=o.getBoundingClientRect();return {t:(o.textContent||'').trim().replace(/\s+/g,' ').slice(0,40), x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2), role:o.getAttribute('role')};});
  return JSON.stringify(opts.slice(0,20));
})()
