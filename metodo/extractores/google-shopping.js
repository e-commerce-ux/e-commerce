// Google Shopping: precios reales a los que se vende ya el producto en un país.
// ANTES: abrir https://www.google.com/search?udm=28&q=TERMINO&gl=es&hl=es y esperar 3 s.
//        Otros países: gl=fr&hl=fr, gl=de&hl=de, gl=it&hl=it, gl=uk&hl=en, gl=us&hl=en, gl=ca&hl=en, gl=au&hl=en, gl=nl&hl=nl, gl=pt&hl=pt-PT
// Opciones:
//   filtro: expresiones que deben salir TODAS en el título. Sin ella, el precio central mezcla productos distintos.
//           Para una lámpara con pinza: filtro: ["l[aá]mpara", "pinza|clip"]
//   excluye: expresión que no debe salir.
//   muestra: ofertas que devuelve de ejemplo.
// min, p25, mediana, p75 y max son de las ofertas comparables; «mediana_todas» es la de todo lo leído.
// «mas_baratas» dice quién vende más barato: si es Amazon con el mismo producto, es el primer riesgo del informe.
// «anunciantes»: tiendas que pagan por salir en Google con ese producto: dominio | precio | enlace directo. Son competidores activos aunque no salgan en Meta.
// No pulses los resultados patrocinados: cada clic le cuesta dinero a la tienda. Aquí el enlace se lee sin pulsar.
// No cuenta artículos usados ni dos veces la misma oferta. Cada línea: título | precio | tienda | reseñas | envío.
// Repetir en la misma pestaña, sin volver a pegar el código:  await eval("(" + sessionStorage.dx_shopping + ")")({ filtro: ["l[aá]mpara"], muestra: 8 })
const extrae = async ({ muestra = 16, filtro = [], excluye = null } = {}) => {
const DINERO = /(?:[€£$]|US\$|CA\$|A\$)\s?\d[\d.,]*|\d[\d.,]*\s?(?:€|£|\$)/;
const num = (s) => { let x = s.replace(/[^\d.,]/g, ""); if (/[.,]\d{2}$/.test(x)) x = x.slice(0, -3).replace(/[.,]/g, "") + "." + x.slice(-2); else x = x.replace(/[.,]/g, ""); return +x || null; };
const empieza = (s) => new RegExp("^(?:" + DINERO.source + ")").test(s.trim());
const hojas = [...document.querySelectorAll("span,div")].filter((e) => e.childElementCount === 0 && empieza(e.textContent));
const items = [], visto = new Set();
let usados = 0;
for (const h of hojas) {
  let c = h;
  for (let i = 0; i < 9 && c.parentElement; i++) { c = c.parentElement; const L = c.innerText.split("\n").filter(Boolean); if (L.length >= 3 && L.some((x) => x.length > 12 && !empieza(x))) break; }
  const L = c.innerText.split("\n").map((x) => x.trim()).filter(Boolean);
  const i = L.findIndex(empieza);
  if (i < 1) continue;
  const precio = num(L[i].match(DINERO)[0]);
  const resto = L.slice(i + 1).filter((x) => !empieza(x) && !x.startsWith("+"));
  const titulo = [...L.slice(0, i)].sort((a, b) => b.length - a.length)[0];
  const tienda = (resto[0] || "?").replace(/ - Seller$/, "");
  const k = titulo.slice(0, 40) + precio + tienda;
  if (!precio || visto.has(k)) continue;
  visto.add(k);
  if (/^(usado|reacondicionado|used|refurbished|pre-owned|gebraucht|generalüberholt|occasion|d'occasion|reconditionné|usato|ricondizionato|tweedehands|gebruikt|recondicionado)/i.test(tienda)) { usados++; continue; }
  const env = L.find((x) => /env[íi]o|Sin coste|shipping|delivery|livraison|Versand|spedizione|verzend|portes|Gratis|Free/i.test(x) && x.length < 50);
  items.push({ titulo, precio, tienda, envio: env || "", resenas: (L.join(" ").match(/\((\d+[\d.,]*k?\+?)\)/i) || [])[1] || "" });
}
const reglas = [].concat(filtro).map((f) => new RegExp(f, "i")), no = excluye && new RegExp(excluye, "i");
const iguales = items.filter((o) => reglas.every((r) => r.test(o.titulo)) && !(no && no.test(o.titulo)));
const orden = (l) => l.map((o) => o.precio).sort((a, b) => a - b);
const q = (ps, f) => { if (!ps.length) return null; const p = (ps.length - 1) * f, i = Math.floor(p); return Math.round((ps[i] + ((ps[i + 1] ?? ps[i]) - ps[i]) * (p - i)) * 100) / 100; };
const linea = (o) => [o.titulo.slice(0, 70), o.precio, o.tienda, o.resenas, o.envio].join(" | ");
const ps = orden(iguales), pagan = new Map();
for (const e of document.querySelectorAll("[data-dtld]")) {
  const a = [...e.querySelectorAll('a[href^="http"]')].find((x) => !/(^|\.)google\./.test(new URL(x.href).hostname));
  const texto = e.innerText, p = texto.split("\n").find((x) => empieza(x)), d = e.dataset.dtld;
  if (!a || !p || pagan.has(d) || !reglas.every((r) => r.test(texto)) || (no && no.test(texto))) continue;
  const u = new URL(a.href);
  pagan.set(d, [d, num(p.match(DINERO)[0]), u.origin + u.pathname].join(" | "));
}
return {
  fuente: location.href.split("&sei=")[0], fecha: new Date().toISOString().slice(0, 10), leidos: items.length, comparables: iguales.length, usados_sin_contar: usados,
  ...(items.length ? {} : { aviso: "No se ha leído ninguna oferta. Haz una captura: puede ser una verificación de Google o una página sin cargar. No lo anotes como falta de competencia." }),
  min: q(ps, 0), p25: q(ps, 0.25), mediana: q(ps, 0.5), p75: q(ps, 0.75), max: q(ps, 1), mediana_todas: q(orden(items), 0.5),
  anunciantes: [...pagan.values()], mas_baratas: [...iguales].sort((a, b) => a.precio - b.precio).slice(0, 3).map(linea), muestra: iguales.slice(0, muestra).map(linea),
};
};
sessionStorage.dx_shopping = extrae.toString();
await extrae({ muestra: 12 })
