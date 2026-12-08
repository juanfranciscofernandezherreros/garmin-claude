import { WifiOff } from 'lucide-react';
import { fFechaHora } from '@/utils/format';

export function OfflineIndicator({ generado }: { generado: string }) {
  return (
    <p
      role="status"
      className="bg-tarjeta border-borde mt-3 flex items-center gap-2 rounded-lg border px-3 py-2 text-sm"
    >
      <WifiOff className="text-warn size-4 shrink-0" aria-hidden="true" />
      <span>
        Sin conexión: datos guardados el {fFechaHora(generado)}. Para escribir o sincronizar, abre el dashboard en el
        ordenador.
      </span>
    </p>
  );
}
