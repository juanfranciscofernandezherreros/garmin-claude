import type { ReactNode } from 'react';
import { cn } from '@/utils/cn';

export function Metric({ valor, texto, nota, className }: Props) {
  return (
    <div className={cn('bg-tarjeta2 border-borde min-w-0 rounded-xl border px-3 py-2.5', className)}>
      <b className="block text-xl leading-tight font-semibold break-words">{valor}</b>
      <span className="text-suave text-xs">{texto}</span>
      {nota && <small className="text-suave block text-xs">{nota}</small>}
    </div>
  );
}

type Props = { valor: ReactNode; texto: ReactNode; nota?: ReactNode; className?: string };

export function Metrics({ children }: { children: ReactNode }) {
  return <div className="grid grid-cols-[repeat(auto-fit,minmax(130px,1fr))] gap-2">{children}</div>;
}
