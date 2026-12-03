// fills the page with the numbers from data.js and runs the small tester

// small helper: format numbers like 1,234,567
function fmt(n) {
  return Number(n).toLocaleString("en-US");
}

// "1 day", "2 days"
function plural(n, word) {
  return fmt(n) + " " + word + (n === 1 ? "" : "s");
}

// stop if data.js is missing
if (typeof DATA === "undefined") {
  document.getElementById("message").hidden = false;
} else {
  showCards();
  showBars("monthly", DATA.sales.monthly);
  showTable("products", ["Product", "Revenue (\u00a3)"], DATA.sales.top_products);
  showTable("countries", ["Country", "Revenue (\u00a3)"], DATA.sales.top_countries);
  showSegments();
  showModels();
  setupTester();
}

function showCards() {
  const s = DATA.sales.summary;
  const items = [
    [fmt(s.customers), "customers"],
    [fmt(s.orders), "orders"],
    ["\u00a3" + fmt(s.revenue), "revenue"],
    [s.first_date + " to " + s.last_date, "time period"],
  ];
  let html = "";
  for (const [number, label] of items) {
    html += `<div class="card"><div class="number">${number}</div><div class="label">${label}</div></div>`;
  }
  document.getElementById("cards").innerHTML = html;
}

// bar chart with simple divs
function showBars(id, rows) {
  const max = Math.max(...rows.map(r => r.value));
  let html = "";
  for (const r of rows) {
    const width = (r.value / max) * 100;
    html += `<div class="bar-row">
      <div class="bar-label">${r.label}</div>
      <div class="bar-track"><div class="bar" style="width:${width}%"></div></div>
      <div class="bar-value">\u00a3${fmt(r.value)}</div>
    </div>`;
  }
  document.getElementById(id).innerHTML = html;
}

function showTable(id, headers, rows) {
  let html = `<tr><th>${headers[0]}</th><th class="num">${headers[1]}</th></tr>`;
  for (const r of rows) {
    html += `<tr><td>${r.label}</td><td class="num">${fmt(r.value)}</td></tr>`;
  }
  document.getElementById(id).innerHTML = html;
}

function showSegments() {
  let html = `<tr><th>Group</th><th class="num">Customers</th><th class="num">Days since last order</th>
    <th class="num">Orders</th><th class="num">Spent (\u00a3)</th><th class="num">Share of revenue</th></tr>`;
  for (const c of DATA.segments.clusters) {
    html += `<tr><td><b>${c.name}</b></td><td class="num">${fmt(c.customers)}</td>
      <td class="num">${fmt(c.median_recency)}</td><td class="num">${fmt(c.median_frequency)}</td>
      <td class="num">${fmt(c.median_monetary)}</td><td class="num">${c.revenue_share}%</td></tr>`;
  }
  html += `<tr><td colspan="6" class="note">The numbers per group are medians.</td></tr>`;
  document.getElementById("segments").innerHTML = html;
}

function showModels() {
  const m = DATA.model;
  document.getElementById("model-text").textContent =
    `I used the orders until ${m.cutoff} and checked who bought again in the next ${m.days_ahead} days. ` +
    `${m.buy_again_share}% of the ${fmt(m.customers)} customers did. The table shows results on customers the model had not seen.`;

  let html = `<tr><th>Model</th><th class="num">Accuracy</th><th class="num">Precision</th>
    <th class="num">Recall</th><th class="num">F1</th></tr>`;
  for (const r of m.models) {
    html += `<tr><td>${r.name}</td><td class="num">${r.accuracy}</td><td class="num">${r.precision}</td>
      <td class="num">${r.recall}</td><td class="num">${r.f1}</td></tr>`;
  }
  document.getElementById("models").innerHTML = html;
}

// ---- tester ----

function setupTester() {
  document.getElementById("tester").addEventListener("submit", function (event) {
    event.preventDefault();
    checkCustomer();
  });
  document.getElementById("ex-new").addEventListener("click", function () {
    fillExample(200, 1, 150);
  });
  document.getElementById("ex-loyal").addEventListener("click", function () {
    fillExample(10, 12, 3000);
  });
}

function fillExample(r, f, m) {
  document.getElementById("r").value = r;
  document.getElementById("f").value = f;
  document.getElementById("m").value = m;
  checkCustomer();
}

// log + scale like in the Python code: (log(1+x) - mean) / scale
function prepare(values, mean, scale) {
  return values.map((v, i) => (Math.log(1 + v) - mean[i]) / scale[i]);
}

function checkCustomer() {
  const r = Number(document.getElementById("r").value);
  const f = Number(document.getElementById("f").value);
  const m = Number(document.getElementById("m").value);
  const box = document.getElementById("result");

  if (isNaN(r) || isNaN(f) || isNaN(m) || r < 0 || f < 1 || m <= 0) {
    box.hidden = false;
    box.textContent = "Please enter numbers: days 0 or more, orders 1 or more, money more than 0.";
    return;
  }

  // 1) which group? (closest KMeans centre)
  const seg = DATA.segments;
  const z = prepare([r, f, m], seg.scaler_mean, seg.scaler_scale);
  let best = null;
  let bestDistance = Infinity;
  for (const c of seg.clusters) {
    let d = 0;
    for (let i = 0; i < 3; i++) {
      d += (z[i] - c.centroid[i]) ** 2;
    }
    if (d < bestDistance) {
      bestDistance = d;
      best = c;
    }
  }

  // 2) chance to buy again (logistic regression)
  const mod = DATA.model;
  const z2 = prepare([r, f, m], mod.scaler_mean, mod.scaler_scale);
  let score = mod.intercept;
  for (let i = 0; i < 3; i++) {
    score += mod.coef[i] * z2[i];
  }
  const chance = 1 / (1 + Math.exp(-score));

  box.hidden = false;
  box.innerHTML =
    `<div class="big">Group: ${best.name}</div>` +
    `<div>Typical customer in this group: ${plural(best.median_recency, "day")} since the last order, ` +
    `${plural(best.median_frequency, "order")}, \u00a3${fmt(best.median_monetary)} spent.</div>` +
    `<div class="big">Chance to buy again in ${mod.days_ahead} days: ${Math.round(chance * 100)}%</div>`;
}
