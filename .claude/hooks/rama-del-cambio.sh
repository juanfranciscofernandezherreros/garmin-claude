#!/bin/sh
# Bloqueo de Claude Code (spec 0080, regla .claude/rules/git.md): antes de Edit, Write o
# NotebookEdit, un fichero de este repositorio que no esté ignorado por git solo se puede
# tocar en una rama de cambio. Sale con 2 y el motivo para que Claude Code no lo escriba.
# Los ficheros de fuera del proyecto (memoria, carpeta temporal) y los ignorados pasan.

entrada=$(cat)

# Ruta del fichero: file_path (Edit, Write) o notebook_path (NotebookEdit)
fichero=$(printf '%s' "$entrada" | tr -d '\r\n' |
    sed -n 's/.*"\(file_path\|notebook_path\)"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\2/p')
[ -n "$fichero" ] || exit 0
fichero=$(printf '%s' "$fichero" | sed 's#\\\\#/#g; s#\\#/#g')

# Carpeta existente más cercana (el fichero o su carpeta pueden ser nuevos)
carpeta=$(dirname "$fichero")
while [ ! -d "$carpeta" ]; do
    arriba=$(dirname "$carpeta")
    [ "$arriba" = "$carpeta" ] && exit 0
    carpeta=$arriba
done

# ¿Es un checkout de este repositorio? Si no, no es asunto de este bloqueo.
aqui=$(cd "$(dirname "$0")/../.." && pwd)
repo=$(git -C "$aqui" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
suyo=$(git -C "$carpeta" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
[ "$suyo" = "$repo" ] || exit 0

# Los ficheros ignorados por git (datos, dashboard.html, logs) no van a commits: pasan
git -C "$carpeta" check-ignore -q "$fichero" 2>/dev/null && exit 0

. "$aqui/.githooks/comun.sh"
rama=$(git -C "$carpeta" symbolic-ref --short -q HEAD)
es_rama_de_cambio "$rama" && exit 0

echo "Bloqueado: $fichero es del proyecto y su copia de trabajo está en «${rama:-sin rama}», que no es una rama de cambio." >&2
como_crear_rama
exit 2
