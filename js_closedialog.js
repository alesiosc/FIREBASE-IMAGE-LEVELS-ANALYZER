(function(){
  var svg=document.querySelector('[data-icon=xmark]');
  if(!svg) return 'NO_X';
  var btn=svg.closest('button');
  if(!btn) return 'NO_BTN';
  btn.click();
  return 'CLOSED';
})()
