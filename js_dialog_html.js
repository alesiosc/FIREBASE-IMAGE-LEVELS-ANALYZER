(function(){
  var dlg=document.querySelector('[role=dialog]');
  if(!dlg) return 'NO_DIALOG';
  return dlg.innerHTML.slice(0,2500);
})()
