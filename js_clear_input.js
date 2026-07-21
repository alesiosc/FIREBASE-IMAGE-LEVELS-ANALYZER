(function(){
  var inp=document.querySelector('[role=dialog] input');
  if(!inp) return 'NO_INPUT';
  var setter=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
  setter.call(inp,'');
  inp.dispatchEvent(new Event('input',{bubbles:true}));
  return 'cleared';
})()
