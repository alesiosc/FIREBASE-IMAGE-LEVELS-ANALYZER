(function(){
  function all(sel){return [].slice.call(document.querySelectorAll(sel));}
  var roles=all('[role=menu],[role=menuitem],[role=combobox],[role=listbox],[role=option],[role=dialog]');
  var roleInfo=roles.map(function(r){return {role:r.getAttribute('role'), t:(r.textContent||'').trim().slice(0,40)};});
  var inputs=all('input,textarea,[contenteditable=true]').map(function(i){return {ph:i.placeholder||'', cls:(i.className||'').toString().slice(0,30)};});
  var portals=all('[data-radix-popper-content-wrapper]');
  var last=document.body.lastElementChild;
  var last2=last?last.previousElementSibling:null;
  function snap(e){return e?{tag:e.tagName, cls:(e.className||'').toString().slice(0,50), txt:(e.innerText||'').slice(0,120)}:null;}
  return JSON.stringify({bodyChildren:document.body.childElementCount, roleCount:roles.length, roleInfo:roleInfo.slice(0,30), inputs:inputs, portals:portals.length, last:snap(last), last2:snap(last2)});
})()
