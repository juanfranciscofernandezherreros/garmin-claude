# Garmin Claude móvil — prototipo Android e iOS

Capacitor 8 abre el mismo panel HTTPS de Amplify en una WebView para Android y WKWebView para iOS. No incluye credenciales ni datos de salud; necesita Internet. No modifica el frontend, el backend ni la infraestructura de producción.

## Compilación en GitHub Actions

Los workflows están preparados para la rama de prueba y, cuando se integre la PR, para main: se ejecutan al cambiar los ficheros móviles o de compilación correspondientes, y también manualmente. Guardan el SHA de origen y la referencia main. En la rama de prueba verifican que el código de producción indicado coincide con main. La revisión realmente desplegada en Amplify no queda certificada por esta comparación.

| Plataforma | Workflow | Artefacto |
| --- | --- | --- |
| Android | android-apk.yml | Garmin-Claude-Android (APK debug y SHA-256) |
| iOS/iPadOS | ios-ipa.yml | Garmin-Claude-iOS-unsigned (IPA sin firma y SHA-256) |

Descarga y extrae los artefactos de la ejecución en Actions. La APK es una compilación debug; si cambia el certificado habrá que desinstalar la anterior antes de instalarla. La IPA sin firma **no se puede instalar en un iPhone**: necesita firma de Apple y perfil de aprovisionamiento adecuados. No se crean ni se contratan cuentas de Apple, no se cargan secretos y no se publica en TestFlight o App Store.

## Compilación local

Node 22+, dentro de mobile-capacitor: npm install.

- Android: JDK 21, SDK 36. npx cap add android; npm run sync:android; cd android; ./gradlew assembleDebug (gradlew.bat en Windows).
- iOS: macOS con Xcode 26+, SDK iOS y Swift Package Manager. npx cap add ios; npm run sync:ios; npm run open:ios. En Xcode elegir el equipo de firma para un dispositivo autorizado.

server.url está destinado a desarrollo: este wrapper personal no es una versión de distribución. Deben probarse login (actualmente hay un problema comunicado en Android), cookies, navegación, sincronización, PDF y CSV en dispositivos reales. No publicar como release sin revisar autenticación, WebView, firma estable y seguridad. La integración definitiva requiere completar la spec y las comprobaciones de CI.
