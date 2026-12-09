import type { HTMLAttributes, ReactNode } from 'react';
import { cn } from '@/utils/cn';

export function Card({ title, aside, icono, className, children, ...resto }: Props) {
  return (
    <section
      className={cn(
        'bg-tarjeta border-borde shadow-tarjeta min-w-0 rounded-[var(--radius-tarjeta)] border p-4 sm:p-5',
        className,
      )}
      {...resto}
    >
      {title && (
        <h2 className="mb-3 flex flex-wrap items-center justify-between gap-2 text-[15px] leading-tight font-semibold">
          <span className="flex min-w-0 items-center gap-2.5">
            {icono && (
              <span
                className="bg-acento/12 text-acento grid size-8 shrink-0 place-items-center rounded-full"
                aria-hidden="true"
              >
                {icono}
              </span>
            )}
            <span>{title}</span>
          </span>
          {aside}
        </h2>
      )}
      {children}
    </section>
  );
}

type Props = Omit<HTMLAttributes<HTMLElement>, 'title'> & { title?: ReactNode; aside?: ReactNode; icono?: ReactNode };

export function Grid({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn('mt-4 grid grid-cols-1 gap-4 md:grid-cols-12', className)}>{children}</div>;
}
