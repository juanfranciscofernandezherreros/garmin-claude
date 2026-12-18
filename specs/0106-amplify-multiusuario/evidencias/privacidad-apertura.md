# T053 · Borrador de privacidad y retención para la apertura

**Borrador para revisión del propietario. No es un texto aprobado ni acredita cumplimiento legal.** Antes de abrir el
registro, el propietario aprueba (o cambia) cada apartado marcado como «decisión» y, si lo considera necesario, lo
revisa un profesional. Mientras tanto el registro sigue cerrado y la versión del aviso en la web es `borrador-1`.

## Qué se trata y para qué

| Dato | Para qué | Base de tratamiento (decisión) | Dónde |
|---|---|---|---|
| Correo y contraseña | Entrar y recuperar el acceso | Ejecución del servicio pedido | Proveedor de autenticación de Amplify (la contraseña nunca llega a la aplicación) |
| Identificador del proveedor | Vincular la cuenta interna, una sola vez | Ejecución del servicio | `garmin.identidades` (sin correo) |
| Nombre visible y preferencias | Presentación | Ejecución del servicio | `garmin.perfil_cuenta` |
| Peso, báscula, sueño, pulso, seguimiento (datos de salud) | El panel de la propia persona | **Consentimiento explícito** (casilla separada en «Mi cuenta»; sin él no se guardan) | Esquema `garmin`, filas de esa cuenta |
| Notas, comidas, plan y borrador | El panel de la propia persona | Ejecución del servicio | Esquema `garmin` |
| Contadores de uso | Limitar abusos y coste | Interés legítimo (decisión) | `garmin.cuotas_uso`, claves opacas con sal: nunca correo ni IP en claro |

No hay publicidad, perfiles, venta ni cesión de datos. No se usa IA ni Garmin con cuentas que no sean la propietaria.

## Destinatarios y región (decisión)

- AWS (Amplify y Lambda) como encargado, en la región de la rama de Amplify del propietario: confirmar cuál es y que
  el acuerdo de tratamiento de AWS cubre el uso.
- Nadie más. El MCP personal y la IA son de la cuenta propietaria y no leen otras cuentas.

## Conservación y copias (decisión)

- Datos de la cuenta: mientras exista. Al eliminarla: borrado inmediato en la base (fases en
  `backend/app/services/eliminacion_cuenta.py`) y del proveedor cuando lo confirma.
- Marca de supresión: identificador opaco y estado, sin correo ni salud, para no resucitar la cuenta al restaurar
  una copia (`garmin.reaplicar_supresiones()` tras restaurar). Plazo propuesto: el de la copia más antigua + 30 días.
- Contadores de uso: se limpian al día siguiente de caducar (`garmin.limpiar_cuotas()`).
- Registros de la Lambda: 14 días (propietario) y 7 días (función pública), sin correos, IP, cuerpos ni datos.
- Copias de la base: las que haga el propietario con `copia.py`; fuera del repositorio y sin enviarlas a servicios.

## Derechos

- Acceso y portabilidad: «Mi cuenta» → Exportar (JSON en el dispositivo, paginado, con reautenticación).
- Rectificación: la propia persona edita sus datos en el panel.
- Supresión: «Mi cuenta» → Eliminar (confirmación escrita y reautenticación). La cuenta propietaria no se borra así.
- Retirar el consentimiento de salud: casilla en «Mi cuenta»; desde ese momento no se guardan datos de salud nuevos.
- Con el servicio cerrado o en pausa: el propietario atiende las solicitudes a mano (procedimiento en
  `infra/README.md`); decidir el canal de contacto.

## Responsable y contacto (decisión)

Nombre o razón social del responsable y un correo de contacto para privacidad. No se incluyen en el repositorio hasta
que el propietario los decida.

## Incidentes (decisión)

Cerrar altas y operaciones públicas con el interruptor, conservar datos, revisar el informe operativo y avisar a las
personas afectadas y a la autoridad cuando proceda, en los plazos que correspondan.

## T058 · Texto aprobado (2026-12-18)

El propietario aprueba como definitivo el aviso del registro: «He leído el aviso de privacidad: los datos de mi cuenta
son solo míos y puedo exportarlos o borrarlos cuando quiera.» Versión `v1` (`AVISO_VERSION` en `app/entrar.jsx`).
