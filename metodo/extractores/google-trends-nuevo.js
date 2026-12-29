// Google Trends, versión nueva: plan B para cuando Google retire la versión clásica.
// ANTES: abrir https://trends.google.com/explore?q=TERMINO&date=today%205-y&geo=ES&hl=es , esperar 7 s y hacer una captura pequeña.
// Lee los puntos dibujados en la gráfica: 5 años = 61 puntos mensuales (error de lectura de ±1).
const svg = [...document.querySelectorAll("svg")].find((s) => s.getBoundingClientRect().width > 500 && [...s.querySelectorAll("path")].some((p) => /^M0,/.test(p.getAttribute("d") || "")));
const lineas = [...svg.querySelectorAll("path")].filter((p) => /^M0,/.test(p.getAttribute("d") || "") && p.getAttribute("d").length > 800);
const marcas = [...svg.querySelectorAll("text")].map((t) => ({ t: t.textContent.trim(), y: t.getBoundingClientRect().top + t.getBoundingClientRect().height / 2 })).filter((o) => /^(0|20|40|60|80|100)$/.test(o.t));
const y0 = marcas.find((o) => o.t === "0").y, y100 = marcas.find((o) => o.t === "100").y;
const vistos = new Set(), series = [];
for (const p of lineas) {
  const d = p.getAttribute("d");
  if (vistos.has(d)) continue;
  vistos.add(d);
  const m = p.getScreenCTM();
  const pts = d.slice(1).split("C").map((s, i) => { const n = s.split(",").map(Number); return i === 0 ? [n[0], n[1]] : [n[n.length - 2], n[n.length - 1]]; });
  series.push({ color: p.getAttribute("stroke") || getComputedStyle(p).stroke, puntos: pts.length, valores: pts.map(([x, y]) => Math.round(((y0 - (m.b * x + m.d * y + m.f)) / (y0 - y100)) * 100)).join(",") });
}
({ fuente: location.href, consultado: new Date().toISOString().slice(0, 10), series })
