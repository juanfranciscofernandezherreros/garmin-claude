import type { HTMLAttributes, ReactNode } from 'react';
import { cn } from '@/utils/cn';

export function Card({ title, aside, className, children, ...resto }: Props) {
  return (
    <section
      className={cn('bg-tarjeta border-borde shadow-tarjeta min-w-0 rounded-xl border p-3.5', className)}
      {...resto}
    >
      {title && (
        <h2 className="text-suave mb-2.5 flex flex-wrap items-center justify-between gap-2 text-xs font-semibold tracking-wide uppercase">
          <span>{title}</span>
          {aside}
        </h2>
      )}
      {children}
    </section>
  );
}

type Props = Omit<HTMLAttributes<HTMLElement>, 'title'> & { title?: ReactNode; aside?: ReactNode };

export function Grid({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn('mt-3.5 grid grid-cols-1 gap-3 md:grid-cols-12', className)}>{children}</div>;
}
