// Biblioteca de anuncios de Meta: alcance en la UE y a quién se mostró UN anuncio.
// ANTES: abrir https://www.facebook.com/ads/library/?id=ID_DEL_ANUNCIO , esperar 6 s y hacer una captura pequeña.
// Solo existe para anuncios mostrados en la UE o Reino Unido. El alcance NO son ventas ni demuestra rentabilidad.
// Para repetir se pega el código entero otra vez: Facebook bloquea la llamada corta que usan los demás extractores. No intentes rodearlo.
const extrae = async () => {
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const dlg = () => [...document.querySelectorAll("[role=dialog]")].pop() || document;
const pulsa = (re, raiz = document) => {
  const e = [...raiz.querySelectorAll("div,span,a")].filter((x) => re.test((x.innerText || "").trim()) && (x.innerText || "").trim().length < 60).pop();
  if (!e) return false;
  (e.closest("[role=button]") || e).click();
  return true;
};
pulsa(/^(Ver detalles del anuncio|See ad details)$/, dlg()); await espera(3500);
pulsa(/^(Transparencia por ubicación|Transparency by location)$/, dlg()); await espera(3500);
let t = dlg().innerText;
if (!/Alcance por|Reach by/.test(t)) { pulsa(/^(Unión Europea|European Union)$/, dlg()); await espera(3000); t = dlg().innerText; }
const numero = (s) => +s.replace(/[.,]/g, "");
const alcance = (t.match(/(?:\nAlcance|\nReach)\n([\d.,]+)/) || [])[1];
const filas = [...t.matchAll(/\n([^\n]+)\n(\d{2}-\d{2}|65\+|Unknown|Desconocid[oa])\n(Hombre|Mujer|Desconocido|Male|Female|Unknown)\n([\d.,]+)/g)].map((m) => ({ pais: m[1], edad: m[2], sexo: m[3], n: numero(m[4]) }));
const total = filas.reduce((a, f) => a + f.n, 0) || 1;
const reparto = (k) => Object.fromEntries(Object.entries(filas.reduce((a, f) => { a[f[k]] = (a[f[k]] || 0) + f.n; return a; }, {})).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([c, v]) => [c, Math.round((v / total) * 100) + "%"]));
return { fuente: location.href, fecha: new Date().toISOString().slice(0, 10), desde: (t.match(/(?:En circulación desde el|Started running on)[^\n]+/) || [])[0], alcance_ue: alcance ? numero(alcance) : null, ...(alcance ? {} : { aviso: "Sin dato de alcance, que no es lo mismo que cero: no se ha visto en la UE o la página no ha cargado." }), filas: filas.length, pais: reparto("pais"), edad: reparto("edad"), sexo: reparto("sexo") };
};
await extrae()
