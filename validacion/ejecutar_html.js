// Validador independiente: ejecuta el JavaScript del prototipo con un DOM mínimo
// y devuelve en JSON lo que pinta (tarjetas, cuadre y el texto de las tablas).
// Uso: node validacion/ejecutar_html.js <archivo.html>
"use strict";
const fs = require("fs");
const html = fs.readFileSync(process.argv[2], "utf8");
const mDatos = html.match(/<script id="datos" type="application\/json">([\s\S]*?)<\/script>/);
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
if (!mDatos || scripts.length !== 1) {
  console.log(JSON.stringify({ error: "No se encuentran el bloque de datos y un único script en el HTML" }));
  process.exit(0);
}
const nodos = {};
function nodo(id) {
  if (!nodos[id]) {
    const hijos = {};
    nodos[id] = {
      id, _html: "", textContent: id === "datos" ? mDatos[1] : "", value: "", checked: false,
      className: "", hidden: false, dataset: {},
      set innerHTML(v) { this._html = String(v); }, get innerHTML() { return this._html; },
      querySelector(sel) { return hijos[sel] || (hijos[sel] = { textContent: "" }); },
      addEventListener() {}, setAttribute() {}, _hijos: hijos,
    };
  }
  return nodos[id];
}
global.document = { getElementById: nodo, querySelectorAll: () => [], addEventListener() {}, title: "",
                    createElement: () => ({ click() {} }) };
global.localStorage = { getItem: () => null, setItem() {} };  // sin costes editados
let error = null;
try { (0, eval)(scripts[0]); } catch (e) { error = String(e && e.message || e); }

const texto = h => h.replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">")
  .replace(/&quot;/g, "\"").replace(/\s+/g, " ").trim();
function filas(id) {
  const n = nodos[id];
  if (!n) return [];
  return [...n._html.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map(m =>
    [...m[1].matchAll(/<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/g)].map(c => texto(c[1])));
}
const tarjeta = id => (nodos[id] ? nodos[id]._hijos[".valor"].textContent : null);
console.log(JSON.stringify({
  error,
  titulo: document.title,
  aviso: nodos["aviso-estimacion"] ? texto(nodos["aviso-estimacion"]._html) : null,
  tarjetas: { personal: tarjeta("tarjeta-personal"), gasto: tarjeta("tarjeta-gasto-externo"), total: tarjeta("tarjeta-total") },
  cuadre: nodos["cuadre"] ? { texto: nodos["cuadre"].textContent, clase: nodos["cuadre"].className } : null,
  tablas: Object.fromEntries(["tabla-anio", "tabla-pt", "tabla-personas", "tabla-lineas", "tabla-preguntas"].map(id => [id, filas(id)])),
}));
