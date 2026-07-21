(function(){
  var items = [].slice.call(document.querySelectorAll('[data-slot="command-item"]'))
    .map(function(x){ return x.textContent.trim(); });
  var input = document.querySelector('[data-slot="command-input"]');
  var val = input ? input.value : '(none)';
  return JSON.stringify({count: items.length, inputVal: val, head: items.slice(0,30)});
})()
