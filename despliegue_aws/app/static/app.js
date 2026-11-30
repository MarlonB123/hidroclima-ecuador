const GRUPOS = [
  { titulo: "Lluvia", campos: [
    { id: "precipitacion", etiqueta: "Lluvia promedio de la cuenca", unidad: "mm", min: 0, max: 200, paso: 0.1 },
    { id: "precip_max", etiqueta: "Lluvia del punto más lluvioso", unidad: "mm", min: 0, max: 300, paso: 0.1 },
    { id: "horas_precipitacion", etiqueta: "Horas con lluvia", unidad: "h", min: 0, max: 24, paso: 0.1 },
    { id: "lluvia_7d", etiqueta: "Lluvia acumulada 7 días", unidad: "mm", min: 0, max: 1500, paso: 0.1 },
  ]},
  { titulo: "Atmósfera", campos: [
    { id: "humedad_media", etiqueta: "Humedad relativa", unidad: "%", min: 0, max: 100, paso: 0.1 },
    { id: "nubosidad_media", etiqueta: "Nubosidad", unidad: "%", min: 0, max: 100, paso: 0.1 },
    { id: "presion_media", etiqueta: "Presión al nivel del mar", unidad: "hPa", min: 950, max: 1080, paso: 0.1 },
    { id: "temp_max", etiqueta: "Temperatura máxima", unidad: "°C", min: -10, max: 40, paso: 0.1 },
    { id: "temp_min", etiqueta: "Temperatura mínima", unidad: "°C", min: -15, max: 35, paso: 0.1 },
    { id: "radiacion", etiqueta: "Radiación solar", unidad: "MJ/m²", min: 0, max: 40, paso: 0.01 },
    { id: "viento_max", etiqueta: "Viento máximo", unidad: "km/h", min: 0, max: 150, paso: 0.1 },
  ]},
  { titulo: "Río y temporada", campos: [
    { id: "caudal", etiqueta: "Caudal del río Paute", unidad: "m³/s", min: 0.1, max: 5000, paso: 0.01 },
    { id: "mes", etiqueta: "Mes", unidad: "", tipo: "mes" },
  ]},
];
const MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
  "Septiembre", "Octubre", "Noviembre", "Diciembre"];
const NIVELES = { baja: "Baja", media: "Media", alta: "Alta" };
const num = (v, d = 3) => Number(v).toLocaleString("es-EC", { maximumFractionDigits: d });
const $ = (id) => document.getElementById(id);
let info = null;

function construirFormulario() {
  const cont = $("grupos");
  for (const g of GRUPOS) {
    const fs = document.createElement("fieldset");
    fs.innerHTML = `<legend>${g.titulo}</legend>`;
    for (const c of g.campos) {
      const lab = document.createElement("label");
      const control = c.tipo === "mes"
        ? `<select id="${c.id}" name="${c.id}" required>${MESES.map((m, i) =>
            `<option value="${i + 1}">${m}</option>`).join("")}</select>`
        : `<input id="${c.id}" name="${c.id}" type="number" inputmode="decimal" required
             min="${c.min}" max="${c.max}" step="any">`;
      lab.innerHTML = `<span>${c.etiqueta}${c.unidad ? ` <small>(${c.unidad})</small>` : ""}</span>
        <div class="control">${control}</div><small class="rango" id="r-${c.id}"></small>`;
      fs.appendChild(lab);
    }
    cont.appendChild(fs);
  }
  $("mes").value = new Date().getMonth() + 1;
}

async function cargarInfo() {
  try {
    const r = await fetch("/api/info");
    info = await r.json();
    $("f1").textContent = num(info.metricas_prueba_2023_2025.f1, 2);
    $("origen").textContent = `Modelo cargado desde ${info.modelo_cargado_desde}`;
    for (const [c, [lo, hi]] of Object.entries(info.rangos_historicos)) {
      const el = $(`r-${c}`);
      if (el && c !== "mes") el.textContent = `Histórico: ${num(lo, 2)} – ${num(hi, 2)}`;
    }
  } catch { /* la página sigue funcionando sin la información extra */ }
}

let diaCargado = null; // día real cargado; su resultado se revela solo después de predecir

async function cargarDiaReal() {
  try {
    const dia = await (await fetch("/api/dia-real")).json();
    for (const [c, v] of Object.entries(dia.valores)) {
      $(c).value = v;
      $(c).classList.remove("invalido");
    }
    diaCargado = dia;
    $("nota-ejemplo").hidden = false;
    $("nota-ejemplo").textContent = `Datos reales del ${dia.fecha}. Presiona Predecir y luego compara con lo que pasó al día siguiente.`;
    $("salida").hidden = true;
    $("vacio").hidden = false;
  } catch {
    $("error").textContent = "No se pudo cargar un día real.";
    $("error").hidden = false;
  }
}

function olvidarDiaCargado() {
  // Si se modifica algún valor, ya no es el día real y no se puede comparar
  if (!diaCargado) return;
  diaCargado = null;
  $("nota-ejemplo").textContent = "Valores modificados por el usuario.";
}

function leerFormulario() {
  const datos = {};
  let valido = true;
  for (const g of GRUPOS) for (const c of g.campos) {
    const el = $(c.id);
    el.classList.toggle("invalido", !el.checkValidity() || el.value === "");
    if (!el.checkValidity() || el.value === "") valido = false;
    datos[c.id] = c.tipo === "mes" ? parseInt(el.value, 10) : parseFloat(el.value);
  }
  return valido ? datos : null;
}

async function predecir(ev) {
  ev.preventDefault();
  $("error").hidden = true;
  const datos = leerFormulario();
  if (!datos) {
    $("error").textContent = "Revisa los campos marcados: faltan valores o están fuera del rango permitido.";
    $("error").hidden = false;
    return;
  }
  const boton = $("enviar");
  boton.disabled = true;
  boton.textContent = "Consultando el modelo…";
  try {
    const r = await fetch("/api/predecir", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(datos),
    });
    const res = await r.json();
    if (!r.ok) throw new Error(JSON.stringify(res.detail ?? res));
    mostrar(datos, res);
  } catch (e) {
    $("error").textContent = `No se pudo obtener la predicción: ${e.message}`;
    $("error").hidden = false;
  } finally {
    boton.disabled = false;
    boton.textContent = "Predecir lluvia de mañana";
  }
}

function mostrar(datos, res) {
  $("vacio").hidden = true;
  $("salida").hidden = false;
  const si = res.lluvia_importante_manana;
  $("veredicto").className = `veredicto ${si ? "si" : "no"}`;
  $("icono").textContent = si ? "☔" : "⛅";
  $("veredicto-titulo").textContent = si ? "Lluvia importante mañana" : "Sin lluvia importante mañana";
  $("veredicto-texto").textContent = res.mensaje + (si ? ", suficiente para que suba el caudal hacia Mazar." : ".");
  $("puntaje").textContent = num(res.puntaje_svm);
  $("umbral").textContent = num(res.umbral);
  $("prob").innerHTML = `${num(res.probabilidad_random_forest * 100, 0)} % <span class="nivel ${res.nivel_probabilidad}">${NIVELES[res.nivel_probabilidad]}</span>`;
  const fuera = res.valores_fuera_del_rango_historico;
  $("aviso").hidden = fuera.length === 0;
  $("aviso").textContent = fuera.length
    ? `Atención: ${fuera.join(", ")} está fuera de lo observado entre 2015 y 2025; la predicción es menos confiable.` : "";
  const real = $("real");
  real.hidden = !diaCargado;
  if (diaCargado) {
    const llovio = diaCargado.lluvia_manana_real === 1;
    const manana = new Date(`${diaCargado.fecha}T12:00:00`);
    manana.setDate(manana.getDate() + 1);
    const fechaManana = manana.toLocaleDateString("es-EC", { day: "numeric", month: "long", year: "numeric" });
    real.className = "real";
    real.innerHTML = `<p class="real-titulo">Comparación con el ${fechaManana}</p>
      <table>
        <tr><th>Predicción del modelo</th><td>${si ? "6 mm o más" : "Menos de 6 mm"}</td></tr>
        <tr><th>Lluvia real</th><td>${num(diaCargado.precip_manana_real, 1)} mm · ${llovio ? "6 mm o más" : "menos de 6 mm"}</td></tr>
      </table>`;
  }
  $("enviado").textContent = JSON.stringify(datos, null, 2);
  $("recibido").textContent = JSON.stringify(res, null, 2);
}

construirFormulario();
cargarInfo();
$("dia-real").addEventListener("click", cargarDiaReal);
$("formulario").addEventListener("input", olvidarDiaCargado);
$("formulario").addEventListener("submit", predecir);
