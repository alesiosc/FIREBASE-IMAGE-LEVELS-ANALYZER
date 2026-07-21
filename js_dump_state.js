(function(){
  var chips=[].slice.call(document.querySelectorAll('span.text-sm.font-medium')).map(function(s){return (s.textContent||'').trim();});
  var inp=document.querySelector('input');
  var pc=document.querySelector('[data-slot=popover-content]');
  return JSON.stringify({chips:chips, inputVal: inp?inp.value:null, popover: !!pc, pre: (function(){var p=document.querySelector('pre');return p?p.innerText.slice(0,80):null;})()});
})()
