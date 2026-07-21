(function(){
  var pc=document.querySelector('[data-slot=popover-content]');
  if(!pc) return 'NO_POPOVER';
  var i=pc.querySelector('input');
  return JSON.stringify({html:pc.innerHTML.slice(0,3500), input:i?{ph:i.placeholder,val:i.value}:null});
})()
