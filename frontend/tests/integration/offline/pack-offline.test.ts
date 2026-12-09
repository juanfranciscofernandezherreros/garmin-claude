// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { empaquetar, escaparJson, escaparScript } from '../../../scripts/pack-offline.mjs';

const html = `<!doctype html><html><head><title>x</title>
<script type="module" crossorigin src="./assets/a.js"></script>
<link rel="stylesheet" crossorigin href="./assets/a.css">
</head><body><div id="raiz"></div></body>
</html>
`;

describe('empaquetado sin conexión', () => {
  const salida = empaquetar({
    html,
    js: 'const a="</script>";const b="$&";',
    css: 'body{color:red}',
    snapshot: { texto: '</script><img src=x onerror=alert(1)>' },
  });

  it('no deja referencias a otros ficheros ni a internet', () => {
    expect(salida).not.toMatch(/src="\.\/assets|href="\.\/assets|https?:\/\//);
    expect(salida).toContain("connect-src 'none'");
    expect(salida).toContain('<style>body{color:red}</style>');
  });

  it('la fuente va dentro como data: y la CSP solo admite fuentes data:', () => {
    const conFuente = empaquetar({
      html,
      js: 'x',
      css: "@font-face{font-family:Inter;src:url(data:font/woff2;base64,AAAA) format('woff2')}",
    });
    expect(conFuente).toContain('url(data:font/woff2;base64,AAAA)');
    expect(conFuente).toContain('font-src data:');
    expect(conFuente).not.toMatch(/url\((?!data:)[^)]*\.woff2/);
    expect(conFuente).not.toMatch(/fonts\.(googleapis|gstatic)/);
  });

  it('el script va clásico y detrás del elemento raíz', () => {
    expect(salida).not.toContain('type="module"');
    expect(salida.indexOf('const a=')).toBeGreaterThan(salida.indexOf('id="raiz"'));
    expect(salida).toContain('const b="$&"');
  });

  it('termina donde la APK añade su cordova.js', () => {
    expect(salida.endsWith('</body></html>')).toBe(true);
  });

  it('ni el código ni los datos pueden cerrar el script', () => {
    expect(escaparScript('"</SCRIPT>"')).toBe('"<\\/SCRIPT>"');
    expect(salida.match(/<\/script>/g)).toHaveLength(2);
    expect(salida).not.toContain('<img');
  });

  it('el snapshot se lee igual que se escribió', () => {
    const datos = { texto: '</script> <!-- \u2028 ñ' };
    expect(JSON.parse(escaparJson(datos))).toEqual(datos);
  });
});
