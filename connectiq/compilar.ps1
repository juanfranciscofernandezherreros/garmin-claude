# Compila la app del reloj «Plan» (Connect IQ, spec 0059) para el Forerunner 255.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File connectiq\compilar.ps1 [-Probar] [-Producto fr255m]
#   -Probar   abre el simulador de Connect IQ y carga la app en él.
# Códigos de salida: 0 bien · 3 falta algo (SDK, Java, clave o datos; no se ha compilado) · 1 error al compilar.
# Los datos (resources\jsonData\*.json) los escribe generar_dashboard.py; aquí solo se comprueba que están.
# No pide contraseñas ni datos, no usa la red y no escribe nada en Garmin Connect.
param([switch]$Probar, [string]$Producto = "fr255")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Paso([string]$texto) { Write-Host "  Reloj: $texto" }
function Falta([string]$texto) { Write-Host "  AVISO reloj: $texto. No se ha compilado la app del reloj."; exit 3 }

# 1. Java y el SDK de Connect IQ (lo instala el SDK Manager de Garmin, que guarda la ruta en current-sdk.cfg)
if (-not (Get-Command java -ErrorAction SilentlyContinue)) { Falta "no se encuentra Java (hace falta un JDK 17 o posterior)" }
$cfg = Join-Path $env:APPDATA "Garmin\ConnectIQ\current-sdk.cfg"
$sdk = if ($env:CIQ_SDK) { $env:CIQ_SDK } elseif (Test-Path $cfg) { (Get-Content $cfg -Raw).Trim() } else { $null }
# Si no se marcó ninguno como actual («Use as Current SDK»), el más reciente de los descargados
if (-not $sdk) {
    $ultimo = Get-ChildItem (Join-Path $env:APPDATA "Garmin\ConnectIQ\Sdks") -Directory -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -Last 1
    if ($ultimo) { $sdk = $ultimo.FullName }
}
# El dispositivo se descarga aparte, en la pestaña Devices del SDK Manager
if ($sdk -and -not (Test-Path (Join-Path $env:APPDATA "Garmin\ConnectIQ\Devices\$Producto"))) {
    Falta "falta el dispositivo $Producto. En el SDK Manager, pestaña Devices, descarga el Forerunner 255"
}
if (-not ($sdk -and (Test-Path (Join-Path $sdk "bin\monkeyc.bat")))) {
    Falta "no se encuentra el SDK de Connect IQ. Instálalo con el SDK Manager (developer.garmin.com/connect-iq/sdk), descarga el SDK y el dispositivo Forerunner 255, y vuelve a ejecutar"
}
$bin = Join-Path $sdk "bin"

# 2. Clave de desarrollador, siempre fuera del repositorio
$clave = if ($env:CIQ_CLAVE) { $env:CIQ_CLAVE } else { Join-Path $env:USERPROFILE ".connectiq\developer_key.der" }
if (-not (Test-Path $clave)) {
    Write-Host "  Para crear la clave (una sola vez), en PowerShell:"
    Write-Host "    mkdir `$env:USERPROFILE\.connectiq"
    Write-Host "    openssl genrsa -out `$env:USERPROFILE\.connectiq\developer_key.pem 4096"
    Write-Host "    openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -in `$env:USERPROFILE\.connectiq\developer_key.pem -out `$env:USERPROFILE\.connectiq\developer_key.der"
    Falta "no se encuentra la clave de desarrollador en $clave"
}

# 3. Datos del reloj: los escribe generar_dashboard.py
$faltan = @("hoy", "reloj", "sem0", "sem1", "sem2", "sem3", "sem4") | Where-Object { -not (Test-Path "resources\jsonData\$_.json") }
if ($faltan) { Falta "faltan los datos del reloj ($($faltan -join ', ')): genera antes el dashboard con generar_dashboard.py" }

$version = (Get-Content "resources\jsonData\reloj.json" -Raw -Encoding UTF8 | ConvertFrom-Json).v
if ($version -ne 1) { Falta "los datos del reloj son de otra version ($version; la app espera 1): vuelve a generar con generar_dashboard.py" }

# 4. Compilar
try {
    New-Item -ItemType Directory -Force bin | Out-Null
    Paso "compilando para $Producto..."
    & (Join-Path $bin "monkeyc.bat") -f monkey.jungle -d $Producto -y $clave -o bin\Plan.prg -w 2>&1 | Tee-Object -FilePath bin\compilar.log | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "monkeyc ha fallado (detalle en connectiq\bin\compilar.log)" }
    if (-not (Test-Path bin\Plan.prg)) { throw "no aparece connectiq\bin\Plan.prg" }
    $kb = [math]::Round((Get-Item bin\Plan.prg).Length / 1KB)
    Paso "lista en connectiq\bin\Plan.prg ($kb KB). Para instalarla, copia ese fichero a GARMIN\APPS del reloj conectado por USB."
} catch {
    Write-Host "  ERROR reloj: $_"
    exit 1
}

# 5. Simulador (opcional)
if ($Probar) {
    Paso "abriendo el simulador..."
    Start-Process (Join-Path $bin "simulator.exe")
    Start-Sleep -Seconds 5
    & (Join-Path $bin "monkeydo.bat") bin\Plan.prg $Producto
}
exit 0
