import { useState, type FormEvent } from 'react';
import { Input, Textarea } from '@/components/common/Field';
import { Button } from '@/components/ui/button';

type Props = {
  fechaInicial: string;
  enviando: boolean;
  /** Si falla, el formulario se queda como está para no perder lo escrito. */
  onSubmit(nota: { fecha: string; texto: string }): Promise<unknown>;
};

export function NoteForm({ fechaInicial, enviando, onSubmit }: Props) {
  const [fecha, setFecha] = useState(fechaInicial);
  const [texto, setTexto] = useState('');
  const [aviso, setAviso] = useState('');

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    if (!fecha || !texto.trim()) return setAviso('Falta la fecha o el texto.');
    setAviso('');
    onSubmit({ fecha, texto: texto.trim() }).then(
      () => setTexto(''),
      () => undefined,
    );
  };

  return (
    <form onSubmit={enviar} className="flex flex-col items-start gap-2" noValidate>
      <Input type="date" value={fecha} onChange={(e) => setFecha(e.target.value)} aria-label="Fecha" required />
      <Textarea
        value={texto}
        onChange={(e) => setTexto(e.target.value)}
        maxLength={2000}
        rows={3}
        placeholder="Qué quieres apuntar"
        aria-label="Texto de la nota"
        required
      />
      <Button type="submit" variante="principal" disabled={enviando}>
        Añadir nota
      </Button>
      {aviso && (
        <p role="alert" className="text-warn">
          {aviso}
        </p>
      )}
    </form>
  );
}
