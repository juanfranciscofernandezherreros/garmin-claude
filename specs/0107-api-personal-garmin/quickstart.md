# Cómo probar la spec 0107

1. Crea la clave en https://connect.garmin.com/app/settings/personalApiToken («Create Key», acepta las condiciones, elige la caducidad, cópiala: solo se ve una vez).
2. En `.env` de la carpeta principal (nunca en el chat ni en git):

   ```
   GARMIN_PERSONAL_API_KEY=la-clave
   GARMIN_PERSONAL_API_KEY_CADUCA=AAAA-MM-DD
   ```

3. Comprueba que conecta (no guarda nada):

   ```powershell
   .\.venv\Scripts\python.exe backend\app\cli\garmin_personal.py comprobar
   ```

4. Mide las formas (solo nombres y tipos de campos, en `specs\0107-api-personal-garmin\formas\`, que no va a git):

   ```powershell
   .\.venv\Scripts\python.exe backend\app\cli\garmin_personal.py formas
   ```

5. En la nube (tras el despliegue autorizado): secretos de Amplify `GARMIN_PERSONAL_API_KEY` y `GARMIN_PERSONAL_API_KEY_CADUCA`.
