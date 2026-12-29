// Biblioteca de anuncios de Meta: listado de anuncios activos por país.
// ANTES: abrir https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ES&q=TERMINO&search_type=keyword_unordered&media_type=all
//        esperar 6 s y hacer una captura pequeña. No hace falta iniciar sesión.
// PARA DESCUBRIR: cambia media_type=all por media_type=video y añade &start_date[min]=AAAA-MM-DD&start_date[max]=AAAA-MM-DD,
//        de hace siete meses a hace cinco semanas. Salen primero los anuncios que más gente ve de los que han aguantado.
// CON EL PANEL OCULTO no carga más al bajar: window.scrollTo(0, document.body.scrollHeight), captura pequeña, repite, y al final el extractor.
// Opciones:
//   bajadas: cada una carga unos 30 anuncios más.
//   filtro: lo que debe contener el anuncio para contarlo. Cada elemento es obligatorio y "|" separa alternativas:
//           ["escoba", "goma|silicona"] = que diga escoba y, además, goma o silicona. La búsqueda de Meta mezcla productos
//           que no tienen nada que ver: sin filtro los recuentos no valen. Lee los textos para confirmar que son del producto.
//   cerca: letras de separación máxima entre esas palabras (80). Evita contar "las tres escobas" y "noche mágica" como escoba mágica.
//   breve: true = una línea por anunciante (para comparar países sin gastar texto). lineas: cuántas como mucho (8).
//   desde_dias: solo anuncios que llevan al menos esos días y que la gente ve. Para descubrir productos: { desde_dias: 30, breve: true, lineas: 30, bajadas: 4 }
// anuncios_30_dias no cuenta los que Meta marca como "número de impresiones bajo": llevan tiempo activos, pero casi nadie los ha visto.
// Para repetir se pega el código entero otra vez: Facebook bloquea la llamada corta que usan los demás extractores. No intentes rodearlo.
const extrae = async ({ bajadas = 1, breve = false, filtro = [], cerca = 80, desde_dias = 0, lineas = 8 }) => {
const RE = /(?:Identificador de la biblioteca|Library ID)\D*(\d{8,})/;
const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
for (let i = 0; i < bajadas; i++) { window.scrollTo(0, document.body.scrollHeight); await pausa(1800); }
const cuenta = (e) => (e.innerText.match(/(?:Identificador de la biblioteca|Library ID)/g) || []).length;
const hojas = [...document.querySelectorAll("span,div")].filter((e) => e.childElementCount === 0 && RE.test(e.textContent));
const MES = { ene: 1, feb: 2, mar: 3, abr: 4, may: 5, jun: 6, jul: 7, ago: 8, sep: 9, sept: 9, oct: 10, nov: 11, dic: 12, jan: 1, apr: 4, aug: 8, dec: 12 };
const fecha = (s) => {
  const m = s.match(/(\d{1,2})\s+(?:de\s+)?([a-zé]{3,4})[a-z]*\.?\s+(?:de\s+)?(\d{4})/i)
    || (() => { const k = s.match(/([A-Z][a-z]{2})[a-z]*\s+(\d{1,2}),\s*(\d{4})/); return k ? [0, k[2], k[1], k[3]] : null; })();
  if (!m) return null;
  const mm = MES[m[2].toLowerCase()];
  return mm ? `${m[3]}-${String(mm).padStart(2, "0")}-${String(m[1]).padStart(2, "0")}` : null;
};
const hoy = new Date();
const pasa = [filtro].flat().filter(Boolean).map((x) => new RegExp(x, "i"));
const juntas = (s) => !pasa.length || [...s.matchAll(new RegExp(pasa[0].source, "gi"))].some((m) => {
  const trozo = s.slice(Math.max(0, m.index - cerca), m.index + m[0].length + cerca);
  return pasa.every((re) => re.test(trozo));
});
let leidos = 0;
const ads = [];
for (const h of hojas) {
  let c = h;
  while (c.parentElement && cuenta(c.parentElement) === 1) c = c.parentElement;
  const t = c.innerText;
  leidos += 1;
  const ini = fecha((t.match(/(?:En circulación desde el|Started running on)[^\n]+/) || [""])[0]);
  const pagina = [...c.querySelectorAll('a[href*="facebook.com/"]')].map((a) => a.innerText.trim()).find((x) => x && x.length < 80);
  const destino = [...c.querySelectorAll('a[href*="l.php?u="]')].map((a) => { try { const u = new URL(new URL(a.href).searchParams.get("u")); return u.hostname.replace(/^www\./, "") + u.pathname; } catch { return null; } }).find(Boolean);
  if (!juntas(t.slice(t.search(RE)) + " " + (destino || ""))) continue;
  const dias = ini ? Math.round((hoy - new Date(ini)) / 864e5) : null, pocas = /impresiones bajo|low impression/i.test(t);
  if (desde_dias && (pocas || (dias || 0) < desde_dias)) continue;
  const versiones = +(t.match(/(\d+)\s+(?:anuncios usan|ads use)/) || [0, 1])[1];
  const precios = (t.match(/\d+[.,]\d{2}\s?€|€\s?\d+[.,]?\d*|£\s?\d+[.,]?\d*|\$\s?\d+[.,]?\d*|\d+\s?€/g) || []).slice(0, 3);
  const texto = t.split("\n").map((x) => x.trim()).filter((x) => x.length > 45 && !RE.test(x)).sort((a, b) => b.length - a.length)[0] || "";
  ads.push({ id: t.match(RE)[1], anunciante: pagina || "?", desde: ini, dias, versiones, destino, precios, video: !!c.querySelector("video"), pocas, texto: texto.slice(0, 160) });
}
const grupos = {};
for (const a of ads) {
  const g = (grupos[a.anunciante] ??= { anunciante: a.anunciante, anuncios: 0, versiones: 0, sin_ver: 0, dias_max: 0, id_mas_antiguo: null, destino: a.destino, precios: new Set(), videos: 0, texto: a.texto });
  g.anuncios += 1; g.versiones += a.versiones; g.sin_ver += a.pocas ? 1 : 0; g.videos += a.video ? 1 : 0;
  if ((a.dias || 0) >= g.dias_max) { g.dias_max = a.dias || 0; g.id_mas_antiguo = a.id; g.texto = a.texto; }
  a.precios.forEach((p) => g.precios.add(p));
}
const orden = Object.values(grupos).sort((a, b) => b.dias_max - a.dias_max);
return {
  fuente: location.href, fecha: hoy.toISOString().slice(0, 10), pais: new URL(location.href).searchParams.get("country"),
  total_declarado: (document.body.innerText.match(/~?[\d.,]+ (?:resultados|results)/) || [null])[0],
  ...(leidos ? {} : { aviso: "No se ha leído ningún anuncio. Haz una captura: solo es un 0 de verdad si Meta dice que no hay resultados." }),
  anuncios_leidos: leidos, del_producto: ads.length, anunciantes: Object.keys(grupos).length, con_pocas_impresiones: ads.filter((a) => a.pocas).length,
  anuncios_30_dias: ads.filter((a) => a.dias >= 30 && !a.pocas).length,
  por_anunciante: breve ? orden.slice(0, lineas).map((g) => `${g.anunciante}: ${g.anuncios} anuncios${g.versiones > g.anuncios ? ` en ${g.versiones} versiones` : ""}${g.sin_ver ? ` (${g.sin_ver} casi sin ver)` : ""}, ${g.dias_max} días (${g.id_mas_antiguo}), ${g.destino || "?"} · ${[...g.precios][0] || ""} ${g.texto.slice(0, desde_dias ? 110 : 70)}`) : orden.map((g) => ({ ...g, precios: [...g.precios].join(" ") })),
};
};
await extrae({ filtro: [] })
