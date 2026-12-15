import { quitarEspacios } from "./python.mts";

type Consulta = (
  sql: string,
  valores: (string | number)[],
) => Promise<Record<string, unknown>[]>;

export class ErrorApunte extends Error {
  estado: number;
  constructor(estado: number, mensaje: string) {
    super(mensaje);
    this.estado = estado;
  }
}

function validar(condicion: unknown, mensaje?: string): asserts condicion {
  if (!condicion)
    throw new ErrorApunte(mensaje ? 400 : 422, mensaje ?? "Datos no válidos.");
}

// El adaptador HTTP debe resolver el usuario desde la sesión y nunca desde el cuerpo.
export function apuntes(
  consultar: Consulta,
  usuario: number,
  tipo: "notas" | "comidas",
  hoy: string,
) {
  if (!Number.isSafeInteger(usuario) || usuario <= 0)
    throw new ErrorApunte(403, "Acceso denegado.");
  const comida = tipo === "comidas";
  const tabla = comida ? "garmin.comidas" : "garmin.notas";
  const campos =
    "id, CAST(fecha AS TEXT) AS fecha, " +
    (comida ? "momento, " : "") +
    "texto";
  const orden = comida ? "fecha DESC, momento, id" : "fecha DESC, id";

  function datos(entrada: unknown, alta: boolean) {
    validar(entrada && typeof entrada === "object" && !Array.isArray(entrada));
    const { fecha, texto, momento } = entrada as Record<string, unknown>;
    validar(Object.keys(entrada).length === 1 + Number(alta) + Number(comida));
    validar(
      typeof texto === "string" && (!comida || Number.isInteger(momento)),
    );
    if (alta) {
      validar(typeof fecha === "string");
      const dia = new Date(fecha);
      validar(
        /^\d{4}-\d{2}-\d{2}$/.test(fecha) &&
          !fecha.startsWith("0000") &&
          Number.isFinite(dia.getTime()) &&
          dia.toISOString().slice(0, 10) === fecha,
        "La fecha no es válida.",
      );
      validar(
        !comida || fecha <= hoy,
        "No se apuntan comidas de días que no han llegado.",
      );
    }
    const valores: (number | string)[] = [];
    if (alta) valores.push(fecha as string);
    if (comida) {
      validar(
        typeof momento === "number" && momento >= 1 && momento <= 6,
        "El momento del día no es válido.",
      );
      valores.push(momento);
    }
    const limpio = quitarEspacios(texto);
    validar(
      limpio && [...limpio].length <= 2000,
      "El texto debe tener entre 1 y 2000 caracteres.",
    );
    return [...valores, limpio];
  }

  async function modificar(id: number, cambio?: (number | string)[]) {
    validar(Number.isSafeInteger(id) && id >= 0 && id <= 999999999999999);
    const asignar = comida ? "momento=$3, texto=$4" : "texto=$3";
    const accion = cambio
      ? `UPDATE ${tabla} SET ${asignar}, modificada=CURRENT_TIMESTAMP`
      : `DELETE FROM ${tabla}`;
    const [fila] = await consultar(
      `${accion} WHERE user_id=$1 AND id=$2 RETURNING ${campos}`,
      [usuario, id, ...(cambio ?? [])],
    );
    if (!fila)
      throw new ErrorApunte(
        404,
        comida ? "Ese apunte ya no existe." : "Esa nota ya no existe.",
      );
    return fila;
  }

  return {
    async listar() {
      return {
        items: await consultar(
          `SELECT ${campos} FROM ${tabla} WHERE user_id=$1 ORDER BY ${orden}`,
          [usuario],
        ),
      };
    },
    async crear(entrada: unknown) {
      const columnas = comida ? "fecha,momento,texto" : "fecha,texto";
      const params = comida ? "$1,$2,$3,$4" : "$1,$2,$3";
      const [fila] = await consultar(
        `INSERT INTO ${tabla} (user_id,${columnas}) VALUES (${params}) RETURNING ${campos}`,
        [usuario, ...datos(entrada, true)],
      );
      if (!fila) throw new ErrorApunte(500, "No se ha podido completar.");
      return fila;
    },
    cambiar: (id: number, entrada: unknown) =>
      modificar(id, datos(entrada, false)),
    borrar: (id: number) => modificar(id),
  };
}
