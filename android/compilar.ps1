# Compila la app nativa en Kotlin con los datos actuales y, si hay un móvil conectado por USB, la instala (spec 0033).
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File android\compilar.ps1 [-SinInstalar]
# Códigos de salida: 0 bien · 3 faltan herramientas (no se ha compilado) · 1 error al compilar.
# assets\datos.json lo escribe generar_dashboard.py; aquí solo se comprueba.
param([switch]$SinInstalar)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$raiz = Split-Path $PSScriptRoot
$py = Join-Path $raiz ".venv\Scripts\python.exe"

function Paso([string]$texto) { Write-Host "  NATIVA: $texto" }
function Falta([string]$texto) { Write-Host "  AVISO NATIVA: $texto. No se ha compilado la app nativa; la web sí está al día."; exit 3 }

# 1. Herramientas: Java y el SDK de Android (Gradle lo trae el wrapper)
if (-not (Get-Command java -ErrorAction SilentlyContinue) -and -not ($env:JAVA_HOME -and (Test-Path $env:JAVA_HOME))) { Falta "no se encuentra Java" }
$sdk = if ($env:ANDROID_HOME) { $env:ANDROID_HOME } elseif ($env:ANDROID_SDK_ROOT) { $env:ANDROID_SDK_ROOT } else { Join-Path $env:LOCALAPPDATA "Android\Sdk" }
if (-not (Test-Path $sdk)) { Falta "no se encuentra el SDK de Android" }
$env:ANDROID_HOME = $sdk

try {
    # 2. Los datos deben ser los de la última generación
    & $py (Join-Path $raiz "comprobar.py") android
    if ($LASTEXITCODE -ne 0) { throw "datos.json no está al día" }
    # 3. Compilar
    Paso "compilando..."
    & .\gradlew.bat assembleDebug --console=plain -q
    if ($LASTEXITCODE -ne 0) { throw "gradlew assembleDebug ha fallado" }
    $origen = "app\build\outputs\apk\debug\Entrenamientos.apk"
    if (-not (Test-Path $origen)) { throw "no aparece $origen" }
    New-Item -ItemType Directory -Force dist | Out-Null
    Copy-Item $origen dist\Entrenamientos.apk -Force
    $mb = [math]::Round((Get-Item dist\Entrenamientos.apk).Length / 1MB, 1)
    Paso "lista en android\dist\Entrenamientos.apk ($mb MB)"
} catch {
    Write-Host "  ERROR NATIVA: $_"
    exit 1
}

# 4. Instalar en el móvil si está conectado (depuración USB activada)
if ($SinInstalar) { exit 0 }
$adb = Join-Path $sdk "platform-tools\adb.exe"
if (-not (Test-Path $adb)) { Paso "sin adb: copia dist\Entrenamientos.apk al móvil para instalarla"; exit 0 }
$moviles = @(& $adb devices | Select-String "`tdevice$")
if ($moviles.Count -eq 0) { Paso "no hay ningún móvil conectado por USB: no se instala (la APK queda en dist)"; exit 0 }
# Instala en cada dispositivo conectado (móvil y, si está abierto, el emulador): con varios, adb necesita -s
foreach ($m in $moviles) {
    $serie = ($m.Line -split "`t")[0]
    Paso "instalando en $serie..."
    & $adb -s $serie install -r dist\Entrenamientos.apk
    if ($LASTEXITCODE -ne 0) { Write-Host "  AVISO NATIVA: no se ha podido instalar en $serie; la APK queda en dist" } else { Paso "instalada en $serie" }
}
exit 0
