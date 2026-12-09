import { useState, type FormEvent } from 'react';
import { Select, Textarea } from '@/components/common/Field';
import { Button } from '@/components/ui/button';
import { MOMENTOS } from './comidas';

export type Borrador = { momento: number; texto: string };

type Props = {
  valor: Borrador;
  onChange(b: Borrador): void;
  onSubmit(): void;
  onCancel?(): void;
  enviando: boolean;
  boton: string;
};

export function MealForm({ valor, onChange, onSubmit, onCancel, enviando, boton }: Props) {
  const [aviso, setAviso] = useState('');
  const enviar = (e: FormEvent) => {
    e.preventDefault();
    if (!valor.texto.trim()) return setAviso('Escribe qué has comido.');
    setAviso('');
    onSubmit();
  };
  return (
    <form onSubmit={enviar} className="mt-2 flex flex-col items-start gap-2" noValidate>
      <Select
        value={valor.momento}
        onChange={(e) => onChange({ ...valor, momento: Number(e.target.value) })}
        aria-label="Momento del día"
      >
        {MOMENTOS.map(([n, nombre]) => (
          <option key={n} value={n}>
            {nombre}
          </option>
        ))}
      </Select>
      <Textarea
        value={valor.texto}
        onChange={(e) => onChange({ ...valor, texto: e.target.value })}
        maxLength={2000}
        rows={2}
        placeholder="Qué has comido"
        aria-label="Qué has comido"
        required
      />
      <span className="flex gap-1">
        <Button type="submit" variante="principal" disabled={enviando}>
          {boton}
        </Button>
        {onCancel && <Button onClick={onCancel}>Cancelar</Button>}
      </span>
      {aviso && (
        <p role="alert" className="text-warn">
          {aviso}
        </p>
      )}
    </form>
  );
}
