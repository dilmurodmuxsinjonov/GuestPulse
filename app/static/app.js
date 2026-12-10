const SENTIMENT_UZ = {
  positive: "Ijobiy",
  neutral: "Neytral",
  negative: "Salbiy",
};

const TAB_TITLES = {
  overview: "Biznes Analitika",
  live: "Jonli Tahlil & CSV",
  reviews: "Sharhlar Bazasi",
  model: "ML Model Hisoboti",
};

let trendChart = null;
let distChart = null;
let aspectChart = null;

function sentimentBadge(sentiment) {
  const label = SENTIMENT_UZ[sentiment] || sentiment;
  return `<span class="sentiment-pill pill-${sentiment}">${label}</span>`;
}

async function fetchDashboard() {
  const category = document.getElementById("category-filter").value;
  const sentiment = document.getElementById("sentiment-filter").value;
  const search = document.getElementById("search-input").value.trim();

  const params = new URLSearchParams({ category, sentiment, search });
  const res = await fetch(`/api/dashboard?${params.toString()}`);
  const data = await res.json();

  renderKPIs(data.kpis);
  renderCharts(data);
  renderLeaderboard(data.business_leaderboard);
  renderReviews(data.reviews);
  renderModelMetrics(data.model_metrics);
}

function renderKPIs(kpis) {
  document.getElementById("kpi-total").textContent = kpis.total_reviews;
  document.getElementById("kpi-rating").textContent = `O'rtacha reyting: ${kpis.avg_rating} / 5.0`;
  document.getElementById("kpi-positive").textContent = `${kpis.positive_pct}%`;
  document.getElementById("kpi-neutral").textContent = `${kpis.neutral_pct}%`;
  document.getElementById("kpi-negative").textContent = `${kpis.negative_pct}%`;
  document.getElementById("sidebar-model-name").textContent = kpis.best_model;
}

function renderCharts(data) {
  const months = data.monthly_trend.map((m) => m.month);
  const posSeries = data.monthly_trend.map((m) => m.positive);
  const neuSeries = data.monthly_trend.map((m) => m.neutral);
  const negSeries = data.monthly_trend.map((m) => m.negative);

  if (trendChart) trendChart.destroy();
  trendChart = new Chart(document.getElementById("trendChart"), {
    type: "line",
    data: {
      labels: months,
      datasets: [
        { label: "Ijobiy", data: posSeries, borderColor: "#059669", backgroundColor: "rgba(5,150,105,0.1)", tension: 0.3, fill: true },
        { label: "Neytral", data: neuSeries, borderColor: "#d97706", backgroundColor: "rgba(217,119,6,0.08)", tension: 0.3, fill: false },
        { label: "Salbiy", data: negSeries, borderColor: "#e11d48", backgroundColor: "rgba(225,29,72,0.1)", tension: 0.3, fill: true },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
    },
  });

  const dist = data.sentiment_distribution;
  if (distChart) distChart.destroy();
  distChart = new Chart(document.getElementById("distChart"), {
    type: "doughnut",
    data: {
      labels: ["Ijobiy", "Neytral", "Salbiy"],
      datasets: [
        {
          data: [dist.positive, dist.neutral, dist.negative],
          backgroundColor: ["#059669", "#d97706", "#e11d48"],
          borderWidth: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "65%",
      plugins: { legend: { position: "bottom" } },
    },
  });

  const aspects = data.aspect_insights;
  if (aspectChart) aspectChart.destroy();
  aspectChart = new Chart(document.getElementById("aspectChart"), {
    type: "bar",
    data: {
      labels: aspects.map((a) => a.aspect),
      datasets: [
        { label: "Ijobiy", data: aspects.map((a) => a.positive), backgroundColor: "#059669" },
        { label: "Neytral", data: aspects.map((a) => a.neutral), backgroundColor: "#d97706" },
        { label: "Salbiy", data: aspects.map((a) => a.negative), backgroundColor: "#e11d48" },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { stacked: true }, y: { stacked: true } },
      plugins: { legend: { position: "bottom" } },
    },
  });
}

function renderLeaderboard(rows) {
  const tbody = document.getElementById("leaderboard-body");
  tbody.innerHTML = rows
    .map(
      (r) => `
      <tr>
        <td><strong>${r.business_name}</strong></td>
        <td>${r.category}</td>
        <td>${r.total}</td>
        <td><span class="mono-val">${r.positive_pct}%</span></td>
        <td><span class="mono-val">${r.avg_rating}</span></td>
      </tr>
    `
    )
    .join("");
}

function renderReviews(rows) {
  const tbody = document.getElementById("reviews-body");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:#64748b;">Mos sharhlar topilmadi</td></tr>`;
    return;
  }
  tbody.innerHTML = rows
    .map(
      (r) => `
      <tr>
        <td class="mono-val">${r.date}</td>
        <td><strong>${r.business_name}</strong></td>
        <td>${r.category}</td>
        <td class="mono-val">${r.rating}/5</td>
        <td>${r.review_text}</td>
        <td>${sentimentBadge(r.sentiment)}</td>
        <td>${r.aspects.map((a) => `<span class="aspect-tag">${a}</span>`).join(" ")}</td>
      </tr>
    `
    )
    .join("");
}

function renderModelMetrics(m) {
  if (!m || !m.best_model) return;
  document.getElementById("m-best-name").textContent = m.best_model;
  document.getElementById("m-accuracy").textContent = `${(m.accuracy * 100).toFixed(1)}%`;
  document.getElementById("m-macro-f1").textContent = `${(m.macro_f1 * 100).toFixed(1)}%`;
  document.getElementById("m-cv-f1").textContent = `${(m.cv_macro_f1 * 100).toFixed(1)}%`;
  document.getElementById("m-split-info").textContent = `Train: ${m.train_size} | Test: ${m.test_size}`;

  const compBody = document.getElementById("model-comp-body");
  compBody.innerHTML = (m.model_comparison || [])
    .map(
      (row) => `
      <tr>
        <td><strong>${row.model}</strong></td>
        <td class="mono-val">${(row.cv_macro_f1 * 100).toFixed(2)}%</td>
        <td class="mono-val">${(row.test_accuracy * 100).toFixed(2)}%</td>
        <td class="mono-val">${(row.test_macro_f1 * 100).toFixed(2)}%</td>
      </tr>
    `
    )
    .join("");

  const labels = m.labels || ["negative", "neutral", "positive"];
  const cm = m.confusion_matrix || [];
  const cmWrap = document.getElementById("confusion-matrix-wrap");
  if (cm.length === 3) {
    let html = `<div class="cm-grid"><div></div>`;
    labels.forEach((l) => {
      html += `<div class="cm-head">Pred: ${SENTIMENT_UZ[l]}</div>`;
    });
    cm.forEach((row, i) => {
      html += `<div class="cm-head">Real: ${SENTIMENT_UZ[labels[i]]}</div>`;
      row.forEach((val, j) => {
        const cls = i === j ? "cm-cell cm-diag" : "cm-cell cm-off";
        html += `<div class="${cls}">${val}</div>`;
      });
    });
    html += `</div>`;
    cmWrap.innerHTML = html;
  }

  const perClass = m.per_class || {};
  const pcBody = document.getElementById("per-class-body");
  pcBody.innerHTML = labels
    .map((lbl) => {
      const s = perClass[lbl] || {};
      return `
        <tr>
          <td>${sentimentBadge(lbl)}</td>
          <td class="mono-val">${((s.precision || 0) * 100).toFixed(1)}%</td>
          <td class="mono-val">${((s.recall || 0) * 100).toFixed(1)}%</td>
          <td class="mono-val">${((s.f1_score || 0) * 100).toFixed(1)}%</td>
          <td class="mono-val">${s.support || 0}</td>
        </tr>
      `;
    })
    .join("");
}

async function runLivePredict() {
  const text = document.getElementById("live-input").value.trim();
  if (!text) return;

  const res = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  const data = await res.json();
  if (!res.ok) {
    alert(data.detail || "Xatolik yuz berdi");
    return;
  }

  document.getElementById("predict-result").classList.remove("hidden");
  const badge = document.getElementById("res-sentiment-badge");
  badge.className = `sentiment-pill pill-${data.sentiment}`;
  badge.textContent = SENTIMENT_UZ[data.sentiment] || data.sentiment;
  document.getElementById("res-confidence").textContent = `${(data.confidence * 100).toFixed(1)}%`;

  const pPos = (data.probabilities.positive * 100).toFixed(1);
  const pNeu = (data.probabilities.neutral * 100).toFixed(1);
  const pNeg = (data.probabilities.negative * 100).toFixed(1);

  document.getElementById("bar-pos").style.width = `${pPos}%`;
  document.getElementById("bar-neu").style.width = `${pNeu}%`;
  document.getElementById("bar-neg").style.width = `${pNeg}%`;
  document.getElementById("val-pos").textContent = `${pPos}%`;
  document.getElementById("val-neu").textContent = `${pNeu}%`;
  document.getElementById("val-neg").textContent = `${pNeg}%`;

  document.getElementById("res-aspects").innerHTML = data.aspects
    .map((a) => `<span class="aspect-tag">${a}</span>`)
    .join("");
  document.getElementById("res-normalized").textContent = data.normalized_text || "—";
}

async function runBatchAnalyze() {
  const fileInput = document.getElementById("csv-file-input");
  if (!fileInput.files.length) {
    alert("Iltimos, avval CSV faylni tanlang.");
    return;
  }
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  const res = await fetch("/api/analyze-batch", { method: "POST", body: formData });
  const data = await res.json();
  if (!res.ok) {
    alert(data.detail || "CSV tahlilida xatolik.");
    return;
  }

  document.getElementById("batch-result").classList.remove("hidden");
  const s = data.summary;
  document.getElementById("batch-summary").innerHTML = `
    <span class="badge">Jami: ${s.total}</span>
    <span class="sentiment-pill pill-positive">Ijobiy: ${s.positive}</span>
    <span class="sentiment-pill pill-neutral">Neytral: ${s.neutral}</span>
    <span class="sentiment-pill pill-negative">Salbiy: ${s.negative}</span>
  `;

  document.getElementById("batch-body").innerHTML = data.results
    .map(
      (r) => `
      <tr>
        <td>${r.text}</td>
        <td>${sentimentBadge(r.sentiment)}</td>
        <td class="mono-val">${(r.confidence * 100).toFixed(1)}%</td>
      </tr>
    `
    )
    .join("");
}

function setupEventListeners() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const tab = btn.dataset.tab;
      document.getElementById(`tab-${tab}`).classList.add("active");
      document.getElementById("page-title").textContent = TAB_TITLES[tab] || "GuestPulse";
    });
  });

  document.getElementById("category-filter").addEventListener("change", fetchDashboard);
  document.getElementById("sentiment-filter").addEventListener("change", fetchDashboard);
  document.getElementById("search-input").addEventListener("input", fetchDashboard);
  document.getElementById("predict-btn").addEventListener("click", runLivePredict);
  document.getElementById("batch-btn").addEventListener("click", runBatchAnalyze);

  document.querySelectorAll(".chip-btn").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.getElementById("live-input").value = chip.dataset.sample;
      runLivePredict();
    });
  });
}

setupEventListeners();
fetchDashboard();
