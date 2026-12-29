// AliExpress: ficha de un producto (precio, envío, plazo, existencias, vendedor y responsable legal en la UE).
// ANTES: abrir https://es.aliexpress.com/item/ID.html , esperar 5 s y hacer una captura pequeña.
// Lee "avisos": ahí dice lo que la página no enseña (por ejemplo, el envío de una sola unidad). No lo rellenes a ojo.
// Repetir en la misma pestaña, sin volver a pegar el código:  await eval("(" + sessionStorage.dx_ficha + ")")()
const extrae = async () => {
  const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
  for (let i = 0; i < 3; i++) { window.scrollBy(0, 900); await pausa(500); }
  if (document.querySelector('iframe[src*="punish"], iframe[src*="captcha"]')) return { fuente: location.href.split("?")[0], bloqueado: "AliExpress pide comprobar que no eres un robot. No lo resuelvas: que lo haga un socio en este navegador, o sigue con otra fuente." };
  const limpia = (x) => x.replace(/[ \t\u00a0]+/g, " ").replace(/ ?\n\s*/g, "\n");
  const t = limpia(document.body.innerText);
  const uno = (texto, re) => (texto.match(re) || [])[1] || null;
  const num = (s) => (s ? +s.replace(/\.(?=\d{3})/g, "").replace(",", ".") : null);
  // La cabecera acaba donde empiezan las opiniones o los productos recomendados, que llevan sus propios precios y ventas.
  const fin = t.search(/\n(?:Te podría interesar|Valoraciones \(|Valoraciones de clientes|Reseñas? \|)/);
  const cab = t.slice(0, fin > 200 ? fin : 2500);
  const inicio = t.search(/\nVendido por/);
  const compra = inicio >= 0 ? t.slice(inicio, inicio + Math.min(4000, Math.max(600, t.slice(inicio).search(/\nCantidad\n/) + 60))) : "";
  const precio = num(uno(cab, /(\d[\d.]*,\d{2}) ?€/) || uno(compra, /(\d[\d.]*,\d{2}) ?€/));
  if (!precio) return { fuente: location.href.split("?")[0], vacio: "No se ve el precio. Haz una captura: puede que no haya cargado o que el producto ya no exista." };
  const M = "ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic", hoy = new Date();
  const dias = (d, m) => { const f = new Date(hoy.getFullYear(), M.split("|").indexOf(m.toLowerCase()), +d); if (f < hoy - 864e5 * 60) f.setFullYear(f.getFullYear() + 1); return Math.max(0, Math.ceil((f - hoy) / 864e5)); };
  const f = compra.match(new RegExp(`(?:(\\d{1,2})(?: de (${M})\\w*\\.?)? ?- ?)?(\\d{1,2}) de (${M})`, "i"));
  const plazo = f ? [f[1] ? dias(f[1], f[2] || f[4]) : dias(f[3], f[4]), dias(f[3], f[4])] : null;
  const envio = uno(compra, /\n((?:[^\n:]{3,25}: ?)?(?:Env[íi]o gratis|\+? ?\d+,\d{2} ?€ de env[íi]o)[^\n]*|Env[íi]o: ?\d+,\d{2} ?€[^\n]*)/i);
  const gratisDesde = num(uno(envio || "", /a partir de (\d[\d.]*,\d{2})/));
  const fuera = /aranceles se calculan al finalizar/i.test(cab + compra);
  const stock = uno(t, /Solo quedan (\d+)/) || uno(compra, /\n(\d+) disponible/);
  // Fabricante y responsable en la UE: sin ellos no se puede vender en la UE (Reglamento 2023/988).
  let legal = "";
  const boton = [...document.querySelectorAll("span,div,a,button")].filter((x) => /^Información sobre conformidad del producto$/.test((x.innerText || "").trim())).pop();
  if (boton) {
    boton.click(); await pausa(2500);
    legal = [...document.querySelectorAll('[class*="modal"],[role=dialog],[class*="popup"],[class*="drawer"],[class*="dialog"]')].map((x) => limpia(x.innerText || "").trim()).filter((x) => x.startsWith("Información sobre conformidad")).sort((a, b) => b.length - a.length)[0] || "";
  }
  const nombre = (titulo) => uno(legal.slice(Math.max(0, legal.indexOf(titulo))), /Nombre: ?([^\n]+)/);
  const fabricante = legal.includes("fabricante") ? nombre("Información del fabricante") : null;
  const responsable = legal.includes("responsable en la UE") ? nombre("Información sobre la persona responsable en la UE") : null;
  // Cuando la página lo separa, valen las cifras de este vendedor; el total suma artículos parecidos de otros.
  const N = "[\\d.,]+(?:K|\\+| mil)*\\+?";
  const a = cab.match(new RegExp(`Este proveedor: ([\\d.]+) valoraciones?, (${N}) ventas?(?: \\| Total: ([^\\n]+))?`, "i"));
  const b = cab.match(new RegExp(`Este vendedor: (${N}) ventas?(?: \\| Ventas totales: ([^\\n]+))?`, "i"));
  const todas = uno(cab, /([\d.]+) valoraciones/);
  const propio = a ? { valoraciones: a[1], ventas: a[2], total: a[3] } : b ? { valoraciones: null, ventas: b[1], total: `${todas} valoraciones, ${b[2]} ventas` } : null;
  const avisos = [];
  if (gratisDesde && precio < gratisDesde) avisos.push(`El envío de una sola unidad no se ve: solo es gratis desde ${gratisDesde} €. Se conoce al llegar al pago.`);
  if (fuera) avisos.push("Sale de fuera de la UE: el arancel y la gestión de aduana se suman al pagar.");
  if (/son de varios vendedores|artículos similares ofrecidos por/i.test(t)) avisos.push(propio ? "La nota incluye artículos similares de otros vendedores." : "Las opiniones y ventas incluyen artículos similares de otros vendedores.");
  if (propio && num(propio.ventas) < 50 && !/K|mil/i.test(propio.ventas)) avisos.push(`Este vendedor solo tiene ${propio.ventas} ventas propias: el resto son de otros.`);
  if (plazo && plazo[1] > 25) avisos.push(`Tarda hasta ${plazo[1]} días: demasiado para venderlo sin avisar muy claro.`);
  if (stock && +stock < 50) avisos.push(`Quedan ${stock} unidades de la opción mostrada.`);
  if (!responsable) avisos.push("La página no enseña responsable en la UE: hay que pedírselo al vendedor antes de vender.");
  return {
    fuente: location.href.split("?")[0], fecha: hoy.toISOString().slice(0, 10), titulo: document.title.slice(0, 100),
    precio, iva_incluido: /precio (?:con|incluye el) IVA/i.test(t), desde_ue: !fuera && /Envío desde UE|Envío local|Sin gastos de importación/i.test(cab + compra),
    nota: num(uno(cab, /\n([1-5](?:[.,]\d)?)\n/)), valoraciones: num(propio ? propio.valoraciones : todas), ventas: propio ? propio.ventas : uno(cab, new RegExp(`(${N}) (?:vendid|ventas)`, "i")),
    solo_este_vendedor: !!propio, total_con_similares: propio ? propio.total || null : null,
    // "Vendido por" puede nombrar a otra empresa: el vendedor del artículo es el que figura en su información legal.
    vendedor: uno(t, /El vendedor de este artículo es ([^\n]+?)\.?\n/) || uno(compra, /Vendido por\s*([^\n]+?)(?:\. Logística[^\n]*|, tramitado por[^\n]*)?\n/), vendedor_positivas: uno(t, /([\d.,]+)% valoraciones positivas/),
    envio, plazo_dias: plazo, devolucion: uno(compra, /\n(Devoluciones[^\n]*)/), stock: stock ? +stock : null,
    fabricante, responsable_ue: responsable,
    opciones: [...new Set([...document.querySelectorAll('[class*="sku-item"] [title], [class*="sku-item"] img[alt]')].map((e) => e.title || e.alt))].slice(0, 12), avisos,
  };
};
sessionStorage.dx_ficha = extrae.toString();
await extrae()
