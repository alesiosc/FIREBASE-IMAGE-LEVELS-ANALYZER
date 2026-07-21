(function(){
  var input = document.querySelector('[data-slot="command-input"]');
  if(!input) return 'NO_INPUT';
  var proto = Object.getPrototypeOf(input);
  var last;
  while(proto && !last){ last = Object.getOwnPropertyDescriptor(proto,'value'); proto = Object.getPrototypeOf(proto); }
  if(!last) last = Object.getOwnPropertyDescriptor(input,'value') || {};
  if(last && last.set){ last.set.call(input, ''); }
  input.dispatchEvent(new Event('input', {bubbles:true}));
  return 'CLEARED';
})()
