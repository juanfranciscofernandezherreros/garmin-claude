import type { ReactNode, TdHTMLAttributes, ThHTMLAttributes } from 'react';
import { cn } from '@/utils/cn';

/** Tabla ancha con su propio desplazamiento, accesible con teclado: la página no se mueve de lado. */
export function Table({
  etiqueta,
  children,
  className,
}: {
  etiqueta: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn('relative max-h-[420px] overflow-auto', className)}
      tabIndex={0}
      role="region"
      aria-label={etiqueta}
    >
      <table className="w-full border-collapse text-[13px] whitespace-nowrap">{children}</table>
    </div>
  );
}

export const Th = ({ className, ...p }: ThHTMLAttributes<HTMLTableCellElement>) => (
  <th
    scope="col"
    className={cn('text-suave border-borde border-b px-2 py-1.5 text-left text-[11px]', className)}
    {...p}
  />
);

export const Td = ({ className, ...p }: TdHTMLAttributes<HTMLTableCellElement>) => (
  <td className={cn('border-borde border-b px-2 py-1.5', className)} {...p} />
);
