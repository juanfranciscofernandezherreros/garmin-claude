import * as Dialog from '@radix-ui/react-dialog';
import { ArrowLeft } from 'lucide-react';
import type { ReactNode } from 'react';
import { Button } from '@/components/ui/button';

/** Ficha lateral: se cierra con el botón, con Escape o pulsando fuera, y devuelve el foco. */
export function Drawer({ titulo, onClose, children }: { titulo: string; onClose(): void; children: ReactNode }) {
  return (
    <Dialog.Root open onOpenChange={(v) => !v && onClose()}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-30 bg-black/45" />
        <Dialog.Content
          aria-describedby={undefined}
          className="bg-fondo text-texto fixed top-0 right-0 bottom-0 z-30 w-[min(760px,100%)] overflow-auto p-4"
        >
          <Button onClick={onClose}>
            <ArrowLeft className="size-4" aria-hidden="true" /> Volver
          </Button>
          <Dialog.Title className="mt-3 text-lg font-semibold">{titulo}</Dialog.Title>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
