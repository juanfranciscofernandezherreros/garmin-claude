export const ID_SNAPSHOT: string;
export function escaparScript(js: string): string;
export function escaparEstilo(css: string): string;
export function escaparJson(datos: unknown): string;
export function empaquetar(partes: { html: string; js: string; css: string; snapshot?: unknown }): string;
