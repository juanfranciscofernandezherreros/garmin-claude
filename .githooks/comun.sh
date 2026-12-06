# Expresiones de la política de Git (regla .claude/rules/git.md, spec 0080).
# Las comparten los hooks de Git y el bloqueo de Claude Code; comprobar.py git avisa si cambian.
RAMA_CAMBIO='^(feature|fix|hotfix|refactor|docs|chore)/[0-9]{4}-[a-z0-9][a-z0-9-]*$'
RAMA_ERRATA='^fix/errata-[a-z0-9][a-z0-9-]*$'
MENSAJE='^(feat|fix|docs|refactor|chore|test|style|perf)(\([0-9]{4}\))?!?: .+'

es_rama_de_cambio() {
    printf '%s\n' "$1" | grep -Eq "$RAMA_CAMBIO" || printf '%s\n' "$1" | grep -Eq "$RAMA_ERRATA"
}

# Número de la spec de una rama de cambio (vacío en las erratas)
numero_de_rama() {
    printf '%s\n' "$1" | sed -n 's#^[a-z]*/\([0-9][0-9][0-9][0-9]\)-.*#\1#p'
}

como_crear_rama() {
    echo "  Crea la rama del cambio desde main antes de tocar nada (regla git.md):" >&2
    echo "    git fetch origin" >&2
    echo "    git switch -c <prefijo>/<NNNN>-<nombre> origin/main" >&2
    echo "  Prefijos: feature/, fix/, hotfix/, refactor/, docs/, chore/ (errata: fix/errata-<nombre>)." >&2
}
