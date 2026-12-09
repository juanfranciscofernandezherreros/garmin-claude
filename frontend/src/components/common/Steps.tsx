/** Lista «momento · qué hacer», con el color de la sesión. */
export function Steps({ pasos, color }: { pasos: readonly (readonly [string, string])[]; color: string }) {
  return (
    <dl>
      {pasos.map(([titulo, texto], i) => (
        <div key={i} className="border-borde flex flex-col gap-x-3 py-2 not-first:border-t sm:flex-row">
          <dt className="min-w-32 font-semibold" style={{ borderLeft: `3px solid ${color}`, paddingLeft: 6 }}>
            {titulo}
          </dt>
          <dd className="m-0">{texto}</dd>
        </div>
      ))}
    </dl>
  );
}
