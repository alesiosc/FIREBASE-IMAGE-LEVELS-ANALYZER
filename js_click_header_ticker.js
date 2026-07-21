(function(){
  var spans=[].concat([].slice.call(document.querySelectorAll('span.text-sm.font-medium'))).filter(function(s){return (s.textContent||'').trim()==='ESU2026';});
  if(!spans.length) return 'NO_SPAN';
  var btn=spans[0].closest('button');
  if(!btn) return 'NO_BTN';
  btn.click();
  return 'clicked btn';
})()
