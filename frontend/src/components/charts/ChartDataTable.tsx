/** Alternativa textual de una gráfica: los mismos valores, en tabla. */
export function ChartDataTable({ titulo, columnas, filas }: { titulo: string; columnas: string[]; filas: string[][] }) {
  return (
    <details className="mt-1 text-xs">
      <summary className="text-suave">Ver datos en tabla</summary>
      <div className="mt-1 max-h-56 overflow-auto" tabIndex={0} role="region" aria-label={`Datos de ${titulo}`}>
        <table className="w-full border-collapse">
          <caption className="sr-only">{titulo}</caption>
          <thead>
            <tr>
              {columnas.map((c) => (
                <th key={c} scope="col" className="text-suave border-borde border-b p-1 text-left">
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filas.map((f, i) => (
              <tr key={i}>
                {f.map((v, j) => (
                  <td key={j} className="border-borde border-b p-1">
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}
