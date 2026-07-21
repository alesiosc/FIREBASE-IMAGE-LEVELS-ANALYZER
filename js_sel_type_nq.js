(function(){
  var input = document.querySelector('[data-slot="command-input"]');
  if(!input) return 'NO_INPUT';
  var last;
  var proto = Object.getPrototypeOf(input);
  while(proto && !last){ last = Object.getOwnPropertyDescriptor(proto,'value'); proto = Object.getPrototypeOf(proto); }
  if(!last) last = Object.getOwnPropertyDescriptor(input,'value') || {};
  if(last && last.set){ last.set.call(input, 'NQU2026'); }
  input.dispatchEvent(new Event('input', {bubbles:true}));
  input.dispatchEvent(new KeyboardEvent('keydown', {key:'N', bubbles:true}));
  return 'TYPED_NQU2026';
})()
