# Compila la APK de Android con el dashboard actual y, si hay un móvil conectado por USB, la instala (spec 0032).
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File apk\compilar.ps1 [-SinInstalar]
# Códigos de salida: 0 bien · 3 faltan herramientas (no se ha compilado) · 1 error al compilar.
# El www (apk\www\index.html) lo escribe generar_dashboard.py; aquí solo se comprueba.
param([switch]$SinInstalar)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$raiz = Split-Path $PSScriptRoot
$py = Join-Path $raiz ".venv\Scripts\python.exe"

function Paso([string]$texto) { Write-Host "  APK: $texto" }
function Falta([string]$texto) { Write-Host "  AVISO APK: $texto. No se ha compilado la APK; la web sí está al día."; exit 3 }

# 1. Herramientas: Node, Java y el SDK de Android
foreach ($c in @("node", "npm", "java")) {
    if (-not (Get-Command $c -ErrorAction SilentlyContinue)) { Falta "no se encuentra $c" }
}
$sdk = if ($env:ANDROID_HOME) { $env:ANDROID_HOME } elseif ($env:ANDROID_SDK_ROOT) { $env:ANDROID_SDK_ROOT } else { Join-Path $env:LOCALAPPDATA "Android\Sdk" }
if (-not (Test-Path $sdk)) { Falta "no se encuentra el SDK de Android" }
$env:ANDROID_HOME = $sdk
# Cordova prioriza CORDOVA_JAVA_HOME; si apunta a un JDK que ya no existe, usa JAVA_HOME o el java del PATH
if ($env:CORDOVA_JAVA_HOME -and -not (Test-Path $env:CORDOVA_JAVA_HOME)) {
    $jdk = $env:JAVA_HOME
    if (-not ($jdk -and (Test-Path $jdk))) { $jdk = Split-Path (Split-Path (Get-Command java).Source) }
    $env:CORDOVA_JAVA_HOME = $jdk; $env:JAVA_HOME = $jdk
}

try {
    # 2. Dependencias (solo la primera vez)
    if (-not (Test-Path "node_modules\cordova")) {
        Paso "instalando Cordova (solo la primera vez)..."
        npm install --no-audit --no-fund
        if ($LASTEXITCODE -ne 0) { throw "npm install ha fallado" }
    }
    # 3. El www debe ser el dashboard actual
    & $py (Join-Path $raiz "comprobar.py") apk
    if ($LASTEXITCODE -ne 0) { throw "el www de la APK no es el dashboard actual" }
    # 4. Compilar
    $cordova = Join-Path $PSScriptRoot "node_modules\cordova\bin\cordova"
    if (-not (Test-Path "platforms\android")) {
        Paso "preparando la plataforma Android (solo la primera vez)..."
        node $cordova platform add android@15.0.0 --no-telemetry
        if ($LASTEXITCODE -ne 0) { throw "cordova platform add ha fallado" }
    }
    Paso "compilando..."
    node $cordova build android --no-telemetry
    if ($LASTEXITCODE -ne 0) { throw "cordova build ha fallado" }
    $origen = "platforms\android\app\build\outputs\apk\debug\GarminAPK.apk"
    if (-not (Test-Path $origen)) { throw "no aparece $origen" }
    New-Item -ItemType Directory -Force dist | Out-Null
    Copy-Item $origen dist\GarminAPK.apk -Force
    $mb = [math]::Round((Get-Item dist\GarminAPK.apk).Length / 1MB, 1)
    Paso "lista en apk\dist\GarminAPK.apk ($mb MB)"
} catch {
    Write-Host "  ERROR APK: $_"
    exit 1
}

# 5. Instalar en el móvil si está conectado (depuración USB activada)
if ($SinInstalar) { exit 0 }
$adb = Join-Path $sdk "platform-tools\adb.exe"
if (-not (Test-Path $adb)) { Paso "sin adb: copia dist\GarminAPK.apk al móvil para instalarla"; exit 0 }
$moviles = @(& $adb devices | Select-String "`tdevice$")
if ($moviles.Count -eq 0) { Paso "no hay ningún móvil conectado por USB: no se instala (la APK queda en dist)"; exit 0 }
# Instala en cada dispositivo conectado (móvil y, si está abierto, el emulador): con varios, adb necesita -s
foreach ($m in $moviles) {
    $serie = ($m.Line -split "`t")[0]
    Paso "instalando en $serie..."
    & $adb -s $serie install -r dist\GarminAPK.apk
    if ($LASTEXITCODE -ne 0) { Write-Host "  AVISO APK: no se ha podido instalar en $serie; la APK queda en dist" } else { Paso "instalada en $serie" }
}
exit 0
