import { cn } from '@/utils/cn';

export type Estado = 'ok' | 'warn' | 'bad' | 'neutral';

const COLOR: Record<Estado, string> = { ok: 'bg-ok', warn: 'bg-warn', bad: 'bg-bad', neutral: 'bg-neutral' };
const NOMBRE: Record<Estado, string> = { ok: 'bien', warn: 'atención', bad: 'mal', neutral: 'sin valoración' };

/** El color nunca va solo: quien no lo ve oye el estado. */
export function StatusDot({ estado }: { estado: Estado }) {
  return (
    <span className={cn('inline-block size-2.5 shrink-0 rounded-full', COLOR[estado])}>
      <span className="sr-only">{NOMBRE[estado]}</span>
    </span>
  );
}
