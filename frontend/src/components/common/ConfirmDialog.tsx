import * as Dialog from '@radix-ui/react-dialog';
import { Button } from '@/components/ui/button';

type Props = {
  abierto: boolean;
  titulo: string;
  descripcion: string;
  confirmar?: string;
  onConfirm(): void;
  onCancel(): void;
};

export function ConfirmDialog({ abierto, titulo, descripcion, confirmar = 'Borrar', onConfirm, onCancel }: Props) {
  return (
    <Dialog.Root open={abierto} onOpenChange={(v) => !v && onCancel()}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-40 bg-black/45" />
        <Dialog.Content className="bg-tarjeta text-texto border-borde fixed top-1/2 left-1/2 z-50 w-[min(420px,92vw)] -translate-x-1/2 -translate-y-1/2 rounded-xl border p-4">
          <Dialog.Title className="text-base font-semibold">{titulo}</Dialog.Title>
          <Dialog.Description className="text-suave mt-2">{descripcion}</Dialog.Description>
          <div className="mt-4 flex justify-end gap-2">
            <Button onClick={onCancel}>Cancelar</Button>
            <Button variante="peligro" onClick={onConfirm}>
              {confirmar}
            </Button>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
