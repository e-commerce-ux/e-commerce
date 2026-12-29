// Google Trends: evolución por meses, interés por país y búsquedas en alza.
// ANTES: abrir https://trends.google.com/trends/explore?hl=es en la pestaña de investigación y esperar 3 s.
// Opciones:
//   q: hasta 5 términos, o identificadores de tema ("/m/0bfy5q"). Un tema vale para todos los idiomas: úsalo solo para comparar países.
//   geo: "ES", "FR"... o "" para todo el mundo (así devuelve también el interés por país).
//   separado: true = cada término con su propia escala de 0 a 100 (para estudiar varios productos). false = todos en la misma escala (para compararlos).
//   buscar_tema: texto con el que buscar el identificador de tema.
// Repetir en la misma pestaña, sin volver a pegar el código:  await eval("(" + sessionStorage.dx_trends + ")")({ q: ["otro"], geo: "ES" })
const extrae = async (op) => {
  const { q = [], geo = "ES", tiempo = "today 5-y", separado = false, buscar_tema = "" } = op;
  const PAISES = ["ES", "FR", "DE", "IT", "GB", "US", "CA", "AU", "NL", "PT"];
  const base = "https://trends.google.com/trends/api/", zona = new Date().getTimezoneOffset(), hoy = new Date().toISOString().slice(0, 10);
  const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
  const pide = async (ruta) => {
    const r = await fetch(base + ruta), t = await r.text();
    try { return JSON.parse(t.slice(t.indexOf("{"))); } catch { return { error: r.status }; }
  };
  if (buscar_tema) {
    const j = await pide(`autocomplete/${encodeURIComponent(buscar_tema)}?hl=es&tz=${zona}`);
    return j.error ? j : { temas: j.default.topics.slice(0, 6) };
  }
  const una = async (terminos) => {
    const req = { comparisonItem: terminos.map((k) => ({ keyword: k, geo, time: tiempo })), category: 0, property: "" };
    const ex = await pide(`explore?hl=es&tz=${zona}&req=${encodeURIComponent(JSON.stringify(req))}`);
    if (ex.error) return { error: ex.error, aviso: "429 = demasiadas consultas seguidas: espera unos minutos, no insistas." };
    const panel = async (tipo, id) => {
      const w = ex.widgets.find((x) => x.id === id || x.id.startsWith(id + "_"));
      if (!w || !w.token) return null;
      await pausa(400);
      const j = await pide(`widgetdata/${tipo}?hl=es&tz=${zona}&req=${encodeURIComponent(JSON.stringify(w.request))}&token=${encodeURIComponent(w.token)}`);
      return j.default || null;
    };
    const s = await panel("multiline", "TIMESERIES"), g = geo ? null : await panel("comparedgeo", "GEO_MAP"), r = await panel("relatedsearches", "RELATED_QUERIES");
    let puntos = (s ? s.timelineData : []).map((p) => ({ f: new Date(p.time * 1000).toISOString().slice(0, 10), v: p.value, parcial: !!p.isPartial }));
    let paso = puntos.length > 1 ? Math.round((new Date(puntos[1].f) - new Date(puntos[0].f)) / 864e5) : null;
    if (paso === 7 && puntos.length > 120) { // semanas a meses: menos ruido y menos texto
      const meses = {};
      puntos.forEach((p) => (meses[p.f.slice(0, 7)] ??= []).push(p));
      puntos = Object.entries(meses).filter(([, x], i) => i > 0 || x.length >= 4)
        .map(([m, x]) => ({ f: m + "-01", v: terminos.map((_, i) => Math.round(x.reduce((a, p) => a + p.v[i], 0) / x.length)), parcial: m === hoy.slice(0, 7) }));
      paso = 30.44;
    }
    const listas = r ? r.rankedList.map((l) => l.rankedKeyword.slice(0, separado ? 6 : 12).map((k) => `${k.query} (${k.formattedValue})`)) : [];
    const mapa = g ? g.geoMapData : [];
    return {
      fuente: `https://trends.google.com/trends/explore?date=${encodeURIComponent(tiempo)}&geo=${geo}&q=${terminos.map(encodeURIComponent).join(",")}`,
      fecha: hoy, inicio: puntos.length ? puntos[0].f : null, paso_dias: paso, ultimo_parcial: puntos.length ? puntos[puntos.length - 1].parcial : null,
      series: Object.fromEntries(terminos.map((k, i) => [k, puntos.map((p) => p.v[i]).join(",")])),
      ...(geo ? {} : { por_pais: Object.fromEntries(PAISES.map((p) => { const x = mapa.find((z) => z.geoCode === p); return [p, x && x.hasData && x.hasData.some(Boolean) ? x.value.join("/") : null]; })) }),
      mas_buscadas: listas[0] || [], en_alza: listas[1] || [],
    };
  };
  if (!separado) return una(q);
  const salida = [];
  for (const k of q) { salida.push(await una([k])); if (salida.at(-1).error) break; await pausa(1200); }
  return salida;
};
sessionStorage.dx_trends = extrae.toString();
await extrae({ q: ["quitapelusas"], geo: "ES" })
