import { Slot } from '@radix-ui/react-slot';
import { cva, type VariantProps } from 'class-variance-authority';
import type { ButtonHTMLAttributes } from 'react';
import { cn } from '@/utils/cn';

const variantes = cva('inline-flex items-center justify-center gap-2 rounded-lg border px-3 py-2 text-sm font-medium', {
  variants: {
    variante: {
      principal: 'border-acento bg-acento text-sobre-acento',
      secundario: 'border-borde bg-tarjeta text-texto',
      peligro: 'border-bad bg-tarjeta text-bad',
    },
  },
  defaultVariants: { variante: 'secundario' },
});

type Props = ButtonHTMLAttributes<HTMLButtonElement> & VariantProps<typeof variantes> & { asChild?: boolean };

export function Button({ className, variante, asChild, type, ...resto }: Props) {
  const Etiqueta = asChild ? Slot : 'button';
  return (
    <Etiqueta
      type={asChild ? undefined : (type ?? 'button')}
      className={cn(variantes({ variante }), className)}
      {...resto}
    />
  );
}
