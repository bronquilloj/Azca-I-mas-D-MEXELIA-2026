// Ejecuta el JavaScript del prototipo con un DOM mínimo y devuelve en JSON lo que pinta.
// Uso: node tests/pintar_html.js <archivo.html> [ediciones-json]
// No es el validador independiente (validacion/): solo sirve a los tests de src/.
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const ediciones = process.argv[3] || null;
const datos = html.match(/<script id="datos" type="application\/json">([\s\S]*?)<\/script>/)[1];
const codigo = html.match(/<script>\r?\n"use strict";([\s\S]*?)<\/script>/)[1];
const els = {};
function el(id) {
  if (!els[id]) {
    const sub = {};
    els[id] = {
      id, _html: "", textContent: id === "datos" ? datos : "", value: "", checked: false, className: "",
      hidden: false, dataset: {},
      set innerHTML(v) { this._html = v; }, get innerHTML() { return this._html; },
      querySelector(sel) { return sub[sel] || (sub[sel] = { textContent: "" }); },
      addEventListener() {}, setAttribute() {}, _sub: sub,
    };
  }
  return els[id];
}
global.document = { getElementById: el, querySelectorAll: () => [], addEventListener() {}, title: "",
                    createElement: () => ({ click() {} }) };
global.localStorage = { getItem: () => ediciones, setItem() {} };
eval('"use strict";' + codigo);
const texto = id => (els[id] ? els[id]._html.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim() : null);
const filas = id => ((els[id] && els[id]._html.match(/<tr>/g)) || []).length;
console.log(JSON.stringify({
  titulo: document.title,
  personal: els["tarjeta-personal"]._sub[".valor"].textContent,
  gasto: els["tarjeta-gasto-externo"]._sub[".valor"].textContent,
  total: els["tarjeta-total"]._sub[".valor"].textContent,
  cuadre: els["cuadre"].textContent, cuadreClase: els["cuadre"].className,
  aviso: els["aviso-estimacion"]._html,
  tablaAnio: texto("tabla-anio"), tablaPreguntas: texto("tabla-preguntas"),
  filasPersonas: filas("tabla-personas"), filasLineas: filas("tabla-lineas"),
}));
