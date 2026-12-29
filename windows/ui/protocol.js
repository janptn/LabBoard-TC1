'use strict'
function decodeTC1(bytes){
 if(bytes.length!==20)return {error:'Falsche Länge'}
 let crc=0
 for(const octet of bytes.subarray(0,19)){
  crc^=octet
  for(let i=0;i<8;i++)crc=((crc<<1)^(crc&128?7:0))&255
 }
 if(crc!==bytes[19])return {error:'CRC-Fehler'}
 if(bytes[0]!==0x54||bytes[1]!==0x43||bytes[2]!==1)return {error:'Unbekanntes Format'}
 const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 const [, , ,sequence,type,flags]=bytes
 const pins=Array.from(bytes.subarray(6,9))
 const [name,labels,roles]=({
  0:['Kein Bauteil'],1:['Messfehler'],
  10:['Widerstand',['R₁ Ω','R₂ Ω']],11:['Kondensator',['C F','ESR Ω']],
  12:['Spule',['R Ω','L H']],20:[(flags>1?flags+' Dioden':'Diode'),['Uf V'],'AK'],
  21:['Zenerdiode',['Uz V']],
  30:[(flags&1?'NPN':flags&2?'PNP':'BJT')+'-Transistor',['hFE','Ube V'],'BCE'],
  31:[(flags&1?'N-Kanal-':flags&2?'P-Kanal-':'')+'FET',[flags&8?'Ugs(off) V':'Uth V','Rds Ω'],'GDS'],
  32:['IGBT',['Uth V'],'GCE'],33:['Triac',['Ugt V'],['G','MT2','MT1']],34:['Thyristor',['Ugt V'],'GAK']
 })[type]||[]
 if(!name||pins.some(p=>p>3))return {error:'Unbekannter Typ oder Pin'}
 const values=[]
 for(const [index,text] of (labels||[]).entries()){
  const offset=9+5*index
  const exponent=view.getInt8(offset+4)
  if(exponent===127)continue
  const [label,unit='']=text.split(' ')
  values.push({label,unit,mantissa:view.getInt32(offset,true),exponent})
 }
 if(type===10&&values.length===1)values[0].label='R'
 const pinout=pins.map((n,i)=>n?(roles?.[i]||'')+n:'').filter(Boolean).join(' – ')
 return {sequence,type,flags,name,pins,pinout,values}
}

function tc1Value({label,unit,mantissa,exponent}){
 const prefixes=new Map([[-12,'p'],[-9,'n'],[-6,'µ'],[-3,'m'],[0,''],[3,'k'],[6,'M'],[9,'G']])
 const val=Number(mantissa+'e'+exponent)
 // ESR and DC resistance of coils are easier to compare in ohms.
 const scaling=unit&&label!=='ESR'&&val?Math.floor(Math.log10(Math.abs(val))/3)*3:0
 const scale=prefixes.has(scaling)?scaling:0
 const f=(val/10**scale).toLocaleString('de-DE',{maximumSignificantDigits:9,useGrouping:false})
 return (label?label+'  ':'')+f+(unit?' '+prefixes.get(scale)+unit:'')
}

