// AliExpress: listado de productos con precio, unidades vendidas y almacén.
// ANTES: abrir https://es.aliexpress.com/w/wholesale-PALABRAS-CON-GUIONES.html?SortType=total_tranpro_desc&shipFromCountry=ES
//        (quita shipFromCountry para ver todos los orígenes), esperar 3 s y hacer una captura pequeña.
//        SortType ordena por pedidos, pero a veces mete productos sin relación o deja la página vacía: entonces, quítalo.
// Si sale un aviso de cookies: "Rechazar cookies". Si sale una verificación, la resuelve la persona.
// Opciones: maximo = productos que devuelve, de más a menos vendidos.
// Cada línea: número | precio | vendidos | nota | almacén | envío | título. Enlace: https://es.aliexpress.com/item/NÚMERO.html
// «no consta UE»: trátalo como de fuera, con aduana, hasta verlo en la ficha. El filtro «Envío desde España» deja pasar productos que salen de fuera.
// Repetir en la misma pestaña, sin volver a pegar el código:  await eval("(" + sessionStorage.dx_lista + ")")({ maximo: 8 })
const extrae = async ({ maximo = 15 } = {}) => {
const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
for (let i = 0; i < 4; i++) { window.scrollBy(0, 1200); await pausa(700); }
if (document.querySelector('iframe[src*="punish"], iframe[src*="captcha"]')) return { fuente: location.href.split("?")[0], bloqueado: "AliExpress pide comprobar que no eres un robot. No lo resuelvas: que lo haga un socio en este navegador, o sigue con otra fuente." };
const num = (s) => { if (!s) return null; s = s.replace(/\s|€|EUR/g, ""); s = /,\d{1,2}$/.test(s) ? s.replace(/\./g, "").replace(",", ".") : s.replace(/,/g, ""); return +s || null; };
const vendidos = (s) => { const m = s.match(/([\d.,]+)\s*(K|mil|M)?\+?\s*(?:vendidos|sold)/i); if (!m) return null; let n = +m[1].replace(/\.(?=\d{3})/g, "").replace(",", "."); if (/k|mil/i.test(m[2] || "")) n *= 1000; if (m[2] === "M") n *= 1e6; return n; };
const vistos = new Set(), items = [];
for (const a of document.querySelectorAll('a[href*="/item/"]')) {
  const id = (a.href.match(/item\/(\d+)/) || [])[1];
  if (!id || vistos.has(id)) continue;
  const t = a.innerText;
  if (!/€/.test(t)) continue;
  vistos.add(id);
  const L = t.split("\n").map((x) => x.trim()).filter(Boolean);
  items.push({
    id, titulo: [...L].sort((x, y) => y.length - x.length)[0].slice(0, 90), vendidos: vendidos(t),
    precio: num((t.match(/\d[\d.]*,\d{2}\s?€|€\s?\d+[.,]\d+/) || [])[0]), nota: (t.match(/\n([1-5](?:\.\d)?)\n/) || [])[1] || "sin nota",
    desde: /Sin gastos de importaci|No import charges/i.test(t) ? "UE" : "no consta UE", envio: /Envío gratis(?! a partir)/.test(t) ? "envío gratis" : "envío sin ver",
  });
}
return {
  fuente: location.href, fecha: new Date().toISOString().slice(0, 10), leidos: items.length, ...(items.length ? {} : { aviso: "No se ha leído ningún producto. Haz una captura antes de concluir que no hay." }),
  items: items.sort((a, b) => (b.vendidos || 0) - (a.vendidos || 0)).slice(0, maximo).map((o) => [o.id, o.precio, `${o.vendidos ?? "?"} vendidos`, o.nota, o.desde, o.envio, o.titulo].join(" | ")),
};
};
sessionStorage.dx_lista = extrae.toString();
await extrae({ maximo: 12 })
