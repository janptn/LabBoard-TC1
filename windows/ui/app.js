'use strict'
const $=id=>document.getElementById(id)
const units=new Map()
const host=window.chrome?.webview
const send=message=>host?.postMessage(message)
const rows=[]
const choices={'Ω':[['Ω',0],['kΩ',3],['MΩ',6]],F:[['pF',-12],['nF',-9],['µF',-6],['mF',-3],['F',0]],
 H:[['µH',-6],['mH',-3],['H',0]],V:[['mV',-3],['V',0]]}
const roles={20:['Anode','Kathode'],30:['Basis','Kollektor','Emitter'],31:['Gate','Drain','Source'],
 32:['Gate','Kollektor','Emitter'],33:['Gate','MT2','MT1'],34:['Gate','Anode','Kathode']}
const descriptions={demo:'Demo · Beispieldaten',search:'Suche läuft',connecting:'Verbinde …',live:'Verbunden',retry:'Neuer Versuch …',
 unavailable:'Bluetooth prüfen',config:'Adresse prüfen',incompatible:'Empfänger nicht kompatibel',
 paused:'Getrennt',offline:'Dienst nicht erreichbar'}
let demo=false,online=false,state='search',selected=null,unsaved=false,saving=false,radioTest=false
function element(tag,text){
 const node=document.createElement(tag)
 node.textContent=text
 return node
}
function canReplace(){return !unsaved||confirm('Messreihe ohne Speichern verwerfen?')}
function preferred(unit){return units.get(unit)||'Auto'}
function display(value,auto=false){
 const choice=!auto&&choices[value.unit]?.find(([u])=>u===preferred(value.unit))
 if(!choice)return tc1Value({...value,label:''})
 const number=Number(value.mantissa+'e'+(value.exponent-choice[1]))
 return number.toLocaleString('de-DE',{maximumSignificantDigits:9,useGrouping:false})+' '+choice[0]
}
function primary(r){
 return r?.values?.find(v=>v.label==='L')||r?.values?.[0]
}
function setButtons(){
 $('clear').disabled=!rows.length||saving
 $('save').disabled=!rows.length||saving
 $('demo').disabled=saving||(!demo&&rows.length>0)
 $('toggle').disabled=saving
 $('demo').hidden=demo
 $('status').classList.toggle('demo',demo)
 $('toggle').textContent=online?'Trennen':'Verbinden'
}
function connection(next){
 state=next
 $('status').textContent=descriptions[next]||'Suche läuft'
 $('status').classList.toggle('live',next==='live')
 setButtons()
 hint()
}
function hint(){
 const row=selected||rows.at(-1)
 const help={
  retry:'TC1 einschalten und andere Bluetooth-Empfänger trennen. Die App versucht es erneut.',
  demo:'Simulierte Messreihe. Für echte Messwerte „Verbinden“ wählen.',
  unavailable:'Windows-Bluetooth prüfen und den TC1 einschalten. Für einen Test ohne Gerät „Demo“ wählen.',
  paused:'Empfang angehalten. Die Messreihe bleibt bis zum Schließen erhalten.',
  connecting:'Die App verbindet sich mit dem Empfänger.',
  search:'Den C3 einschalten. Die App sucht automatisch nach LabBoard-TC1.'
 }
 $('hint').textContent=help[state]||(selected?'Die Anzeige ist angehalten. Neue Messungen laufen weiter in den Verlauf.':
  row?.source==='read'?'Der C3 hat diesen Wert gespeichert. Der Messzeitpunkt ist unbekannt.':
  row?.result.error?'Die Daten waren unvollständig oder fehlerhaft. Bitte erneut messen.':
  !row||row.result.type===0?'Bauteil einlegen und die Starttaste am TC1 drücken.':
  'Zum Vergleichen eine Messung im Verlauf auswählen.')
}
function showUnits(v){
 const box=$('units')
 box.replaceChildren()
 if(!v||!choices[v.unit])return
 for(const [name] of [['Auto'],...choices[v.unit]]){
  const button=element('button',name)
  button.setAttribute('aria-pressed',String(name===preferred(v.unit)))
  button.onclick=()=>{
   units.set(v.unit,name)
   draw()
   Array.from(box.children).find(b=>b.textContent===name)?.focus({preventScroll:true})
  }
  box.append(button)
 }
}
function standard(r,v){
 const out=$('nominal')
 out.replaceChildren()
 if(!v||r.type!==10||r.values.length!==1||v.mantissa<=0)return
 const ohm=Number(v.mantissa+'e'+v.exponent)
 const power=Math.floor(Math.log10(ohm))-1
 const nearest=[10,11,12,13,15,16,18,20,22,24,27,30,33,36,39,43,47,51,56,62,68,75,82,91,100]
 .map(n=>n*10**power).reduce((a,b)=>Math.abs(a-ohm)<=Math.abs(b-ohm)?a:b)
 const diff=((ohm/nearest-1)*100).toLocaleString('de-DE',{signDisplay:'exceptZero',maximumFractionDigits:2})
 out.append('Nächster E24-Wert  ',element('strong',display({mantissa:Math.round(nearest/10**power),exponent:power,unit:'Ω'},true)),
  '  ·  Abweichung  ',element('strong',diff+' %'))
}
function schematic(r){
 const svg=$('circuit')
 svg.replaceChildren()
 svg.setAttribute('hidden','')
 if(!r?.pins||![10,11,12,20].includes(r.type)||(r.type===20&&r.flags>1))return
 const [a,b,c]=r.pins
 if(!a||!b||a===b)return
 const symbols={10:'M-36 0v-12h72v24h-72z',11:'M-36 0h29m0 -19v38m14 -38v38m0 -19h29',
  12:'M-36 0a9 12 0 0 1 18 0a9 12 0 0 1 18 0a9 12 0 0 1 18 0a9 12 0 0 1 18 0',
  20:'M-36 0h22m0 -16v32L14 0zM14 -16v32m0 -16h22'}
 function node(name,attrs){
  const el=document.createElementNS(svg.namespaceURI,name)
  for(const [key,value] of Object.entries(attrs))el.setAttribute(key,value)
  svg.append(el)
  return el
 }
 function branch(start,end,label){
  const x=start*204-108,y=end*204-108,mid=(x+y)/2,d=Math.sign(y-x)
  node('path',{d:'M'+x+' 67V32H'+(mid-36*d)+'M'+(mid+36*d)+' 32H'+y+'V67'})
  node('path',{d:symbols[r.type],transform:'translate('+mid+' 32) scale('+d+' 1)'})
  if(label)node('text',{x:mid,y:64}).textContent=label
 }
 if(c&&r.type===10&&r.values.length===2){
  if(b!==2||a===c)return
  branch(a,b,'R₁')
  branch(b,c,'R₂')
 }else branch(a,b,'')
 svg.removeAttribute('hidden')
}
function pins(r){
 schematic(r)
 $('pinout').textContent=r?.pinout||''
 $('pins').replaceChildren()
 for(let n=1;n<=3;n++){
  const i=r?.pins?.indexOf(n)??-1
  const pin=document.createElement('div')
  pin.className=i<0?'':'used'
  pin.append(element('b',n),i<0?'–':roles[r.type]?.[i]||(r.type===10&&r.pins[2]&&i===1?'Gemeinsam':'Belegt'))
  $('pins').append(pin)
 }
}
function draw(){
 const row=selected||rows.at(-1), r=row?.result, v=primary(r)
 $('source').textContent=row?[(row.source==='read'?'C3-Speicher':row.clock),r.sequence!=null?'#'+r.sequence:'',selected?'Gehalten':''].filter(Boolean).join('  ·  '):'Bereit für Messung'
 $('follow').hidden=!selected
 $('component').textContent=r?.name||r?.error||'Bauteiltester'
 const [number,unit]=v?display(v).split(' '):['–']
 $('mainValue').replaceChildren(number)
 if(unit)$('mainValue').append(element('small',unit))
 $('mainValue').classList.toggle('long',number.length>8)
 $('extra').textContent=(r?.values||[]).filter(x=>x!==v).map(tc1Value).join('  ·  ')
 if(v&&v.label!=='R'&&!['C','L'].includes(v.label))$('extra').textContent=[v.label,$('extra').textContent].filter(Boolean).join('  ·  ')
 showUnits(v)
 standard(r,v)
 pins(r)
 $('count').textContent=rows.length
 const list=$('list'), prev=list.scrollTop
 list.replaceChildren()
 if(!rows.length)list.append(element('p','Hier erscheinen deine Messungen.'))
 for(const item of rows.slice(-100).reverse()){
  const b=document.createElement('button')
  b.setAttribute('aria-pressed',String(item===row))
  const value=primary(item.result)
  b.append(element('b',item.result.name||item.result.error),element('strong',value?display(value):''),
   element('small',[item.source==='read'?'C3-Speicher':item.clock,item.result.pinout?'Pins '+item.result.pinout:''].filter(Boolean).join('  ·  ')))
  b.onclick=()=>{selected=item===selected?null:item;draw()}
  list.append(b)
 }
 if(rows.length>100)list.append(element('p','Letzte 100 Einträge. Der Export enthält die gesamte Messreihe.'))
 list.scrollTop=selected?prev:0
 setButtons()
 hint()
}
$('follow').onclick=()=>{selected=null;draw()}
$('clear').onclick=()=>{
 if(!canReplace())return
 selected=null;rows.length=0;unsaved=false
 if(demo){demo=false;connection('paused')}
 $('note').value='';$('msg').textContent='';$('warning').hidden=true
 draw()
}
$('note').oninput=()=>{unsaved=!demo&&(!!rows.length||!!$('note').value);$('msg').textContent=''}
function csv(){
 const quote=s=>'"'+String(s??'').replaceAll('"','""')+'"'
 const header=['Empfangen','Quelle','Nr.','Bauteil','Pins','Größe 1','Wert 1','Einheit 1','Größe 2','Wert 2','Einheit 2','Hex','Notiz']
 const note=$('note').value.replace(/^(\s*[=+@-])/,"'$1")
 const columns=v=>v?[v.label,String(Number(v.mantissa+'e'+v.exponent)).replace('.',','),v.unit]:['','','']
 const lines=rows.map(({source,received,result:r,hex})=>[received,source==='read'?'C3-Speicher':source==='demo'?'Demo':'Live',
  r.sequence,r.name||r.error,r.pinout,...columns(r.values?.[0]),...columns(r.values?.[1]),hex,note])
 return '\ufeff'+[header,...lines].map(row=>row.map(quote).join(';')).join('\r\n')+'\r\n'
}


let snapshot
function serialized(ext){
 return ext==='csv'?csv():JSON.stringify({transport:demo?'demo':'ble',source:demo?'Beispiel':'LabBoard-TC1',
  note:$('note').value,saved:new Date().toISOString(),timeline:rows},null,2)
}
$('save').onclick=()=>{
 if(!rows.length||saving)return
 const ext=$('format').value.toLowerCase(),body=serialized(ext)
 snapshot={note:$('note').value,length:rows.length}
 saving=true
 setButtons()
 if(host)send('save '+ext+' '+body)
 else{
  const a=element('a','')
  a.download='TC1-Demo.'+ext
  a.href=URL.createObjectURL(new Blob([body]))
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),10000)
  onMessage('saved ok')
 }
}
function add(hex,source,at=new Date()){
 if(!/^[a-f\d]{40}$/i.test(hex)||rows.length>=10000)return
 if(source==='read'&&hex===rows.at(-1)?.hex)return
 const result=decodeTC1(Uint8Array.from(hex.match(/../g),s=>parseInt(s,16)))
 rows.push({source,hex,result,received:at.toISOString(),clock:at.toLocaleTimeString('de-DE')})
 if(source==='notify'){unsaved=true;$('msg').textContent=''}
 if(rows.length>=10000){
  stop()
  $('warning').hidden=false
  $('warning').textContent='10.000 Einträge erreicht. Bitte zuerst die Reihe sichern und dann leeren.'
 }
 draw()
}
function start(){
 if(online||rows.length>=10000)return
 if(demo){$('clear').click();if(demo)return}
 online=true
 connection('search')
 send('start')
}
function stop(){
 online=false
 send('stop')
 connection('paused')
}
function samples(){
 if(rows.length)return
 stop()
 demo=true
 connection('demo')
 const examples=["544301011e01020103f2000000009f020000fde1","54430102140101030065020000fd000000007f29","544301030c0002030034000000fecd010000fabd","544301040b00010300d8030000f815000000fe0e","544301050a0001020037270000ff000000007f3b"]
 examples.forEach((packet,i)=>add(packet,'demo',new Date(2026,0,1,14,32,8+i*12)))
}
function onMessage(text){
 const [kind,payload]=text.split(' ')
 if(kind==='ready'){
  if(payload==='demo'||payload==='test'){
   samples()
   if(payload==='test'){
    const ok=rows.length===5&&rows.every(row=>!row.result.error)&&$('mainValue').textContent==='1,0039kΩ'
     &&$('pins').querySelectorAll('.used').length===2&&JSON.parse(serialized('json')).timeline.length===5
     &&csv().includes('Widerstand')
    send(ok?'test-ok':'test-failed')
   }
  }else{radioTest=payload==='check';start()}
 }else if(kind==='close'){
  if(!saving&&canReplace())send('quit')
 }else if(kind==='saved'){
  saving=false
  if(payload==='ok')unsaved=!demo&&(snapshot.length!==rows.length||snapshot.note!==$('note').value)
  $('msg').textContent=payload==='ok'?snapshot.length+(snapshot.length===1?' Eintrag gespeichert.':' Einträge gespeichert.'):
   payload==='cancel'?'':'Datei konnte nicht gespeichert werden.'
  setButtons()
 }else if(online&&!demo){
  if(kind==='state'&&payload in descriptions&&payload!=='paused')connection(payload)
  if(kind==='read'||kind==='notify'){
   add(payload,kind)
   if(radioTest&&rows.length&&!rows.at(-1).result.error)send('checked '+kind)
  }
 }
}
$('info').onclick=()=>$('help').showModal()
$('dismiss').onclick=()=>$('help').close()
$('demo').onclick=samples
$('toggle').onclick=()=>online?stop():start()
if(host){
 host.addEventListener('message',e=>onMessage(e.data))
 draw()
 send('ready')
}else{
 samples()
 $('toggle').hidden=true
}
