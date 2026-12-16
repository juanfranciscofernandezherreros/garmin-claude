# Garmin Claude Android — prototipo de uso personal

Capacitor 8 abre el panel HTTPS de Amplify en una WebView. No incluye credenciales ni datos de salud; necesita Internet. No modifica el frontend ni el backend de producción. Esta rama es una prueba aislada, no una reintroducción de la aplicación Android retirada en 0095 a main.

GitHub Actions compila una APK debug en cada push a feature/0105-android-capacitor. Descarga el artefacto Garmin-Claude-Android en la ejecución y extrae Garmin-Claude-debug.apk.

Compilación local: Node 22+, JDK 21, SDK 36. Dentro de mobile-capacitor: npm install; npx cap add android; npx cap sync android; cd android; ./gradlew assembleDebug (gradlew.bat en Windows).

server.url está destinado a desarrollo: este wrapper personal no es una versión de distribución. Deben probarse login, cookies, navegación, sincronización, PDF y CSV en Android. No publicar como release sin revisar autenticación, WebView y firma estable. El certificado debug de CI puede cambiar entre ejecuciones.

## 0.2.0 — equivalencia con main

Antes de compilar, CI comprueba que todo el árbol de producción coincide con main (solo excluye los archivos del prototipo Android, su spec y workflow). El artefacto incluye MAIN_COMMIT.txt. La WebView sigue cargando exclusivamente la URL HTTPS de producción; esta comprobación no certifica qué revisión está desplegada en Amplify. Si una APK anterior usa otra firma debug, desinstálala antes de instalar esta versión (se perderá la sesión local, no los datos de la nube).
