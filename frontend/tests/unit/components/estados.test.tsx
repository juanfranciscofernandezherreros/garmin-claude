import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { Metric } from '@/components/common/MetricCard';
import { OfflineIndicator } from '@/components/common/OfflineIndicator';
import { StatusDot } from '@/components/common/StatusIndicator';

describe('indicadores comunes', () => {
  it('una cifra lleva su etiqueta y, si la hay, su nota', () => {
    render(<Metric valor="0" texto="Carreras" nota="este mes" />);
    for (const t of ['0', 'Carreras', 'este mes']) expect(screen.getByText(t)).toBeVisible();
  });

  it('el estado no depende solo del color', () => {
    render(<StatusDot estado="warn" />);
    expect(screen.getByText('atención')).toBeInTheDocument();
  });

  it('sin conexión se dice de cuándo son los datos, aunque sean antiguos', () => {
    render(<OfflineIndicator generado="2020-01-02T09:05:00+01:00" />);
    expect(screen.getByRole('status')).toHaveTextContent('02/01/2020');
  });
});
