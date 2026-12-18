// Spec 0106 (T054): «Mi cuenta» con el servidor de fixtures (/nueva/): perfil, privacidad, exportación paginada con
// reautenticación y confirmación de eliminación. Escritorio y 375 px. DATOS INVENTADOS.
import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';
import { sobrante, vigilar } from './comun';

// El servidor de fixtures guarda el estado de la cuenta de /nueva/: una prueba detrás de otra
test.describe.configure({ mode: 'serial' });

for (const ancho of [1280, 375]) {
  test(`mi cuenta a ${ancho} px`, async ({ page }) => {
    const { errores, ajenas } = vigilar(page);
    await page.setViewportSize({ width: ancho, height: 900 });
    await page.goto('/nueva/index.html#/cuenta');
    await expect(page.getByRole('heading', { name: 'Perfil' })).toBeVisible();
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('Mi cuenta');
    expect(await sobrante(page)).toBeLessThanOrEqual(0);
    expect((await new AxeBuilder({ page }).include('main').analyze()).violations.map((v) => v.id)).toEqual([]);

    await page.getByLabel('Nombre visible (opcional)').fill(`Corredora inventada ${ancho}`);
    await page.getByRole('button', { name: 'Guardar' }).click();
    await expect(page.getByText('Guardado.')).toBeVisible();
    const salud = page.getByRole('checkbox', { name: /datos de salud/ });
    if (!(await salud.isChecked())) await salud.click(); // controlado: lo marca la respuesta del servidor
    await expect(page.getByRole('checkbox', { name: /datos de salud/ })).toBeChecked();

    const descarga = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Exportar' }).click();
    await page.getByLabel('Para continuar, vuelve a escribir tu contraseña').fill('clave larga inventada');
    await page.getByRole('button', { name: 'Confirmar' }).click();
    expect((await descarga).suggestedFilename()).toBe('mis-datos-garmin-claude.json');
    await expect(page.getByText('Exportación descargada en este dispositivo.')).toBeVisible();

    const borrar = page.getByRole('button', { name: 'Eliminar mi cuenta' });
    await expect(borrar).toBeDisabled();
    await page.getByLabel('Confirmación').fill('ELIMINAR MI CUENTA');
    await expect(borrar).toBeEnabled();
    expect(await page.evaluate(() => [Object.keys(localStorage), sessionStorage.length])).toEqual([['theme'], 0]);
    expect(errores.filter((e) => !/status of 401/.test(e))).toEqual([]);
    expect(ajenas).toEqual([]);
  });
}
