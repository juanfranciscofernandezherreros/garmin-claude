'use client';
import {useState} from 'react';

async function consultar(ruta, datos) {
  const respuesta=await fetch('/api/v1/'+ruta,{
    method:datos?'POST':'GET',headers:{'X-Notas':'1','Content-Type':'application/json'},
    body:JSON.stringify(datos),cache:'no-store'
  });
  const resultado=await respuesta.json();
  if (!respuesta.ok) throw Error(resultado.message || 'Error al conectar.');
  return resultado;
}

export default function Inicio(){
  const [items,setItems]=useState(null);
  const [mensaje,setMensaje]=useState('');
  const [ocupado,setOcupado]=useState(false);
  async function enviar(event){
    event.preventDefault();
    setOcupado(true);
    setMensaje('');
    try {
      if(items===null) await consultar('login',Object.fromEntries(new FormData(event.currentTarget)));
      else setMensaje((await consultar('sync',{})).resumen);
      setItems((await consultar('resumen')).items);
    }catch(error){setMensaje(error.message);}
    finally{setOcupado(false);}
  }
  const campo={padding:14,borderRadius:8,border:0,fontSize:16};
  return <main style={{maxWidth:480,margin:'12vh auto',padding:24}}>
    <h1>Mis entrenamientos</h1>
    <form onSubmit={enviar} style={{display:'grid',gap:16}}>
      {items===null?<><label htmlFor="email">Correo electrónico</label>
      <input id="email" name="email" autoComplete="email" type="email" required style={campo}/>
      <label htmlFor="password">Contraseña</label>
      <input id="password" name="password" type="password" autoComplete="current-password" required style={campo}/></>:
      <><h2>Últimas actividades</h2>{items.length===0 && <p>Sin actividades guardadas. Sincroniza para importar las de hoy.</p>}
      {items.map((a,i)=><p key={i}>{a.inicio.slice(0,10)} · {a.tipo} · {(a.distancia_m/1000).toFixed(2)} km</p>)}</>}
      <button disabled={ocupado} style={{...campo,background:'#ff914d',fontWeight:700}}>{ocupado?'Conectando…':items===null?'Entrar':'Sincronizar hoy con Garmin'}</button>
    </form>
    <p role="status">{mensaje}</p>
  </main>
}
