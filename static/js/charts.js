const COLOURS = [
  "#6366f1","#f59e0b","#10b981","#ef4444",
  "#3b82f6","#8b5cf6","#ec4899","#14b8a6","#f97316","#a3e635"
];

function buildPieChart(labels, values) {
  if (!labels.length) return;
  const ctx = document.getElementById("pieChart");
  if (!ctx) return;
  new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: COLOURS, borderWidth: 2, borderColor: "#1e1e2e" }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { position: "bottom", labels: { color: "#cdd6f4", padding: 12, font: { size: 12 } } },
        tooltip: { callbacks: { label: ctx => ` €${ctx.parsed.toFixed(2)}` } }
      }
    }
  });
}

function buildBarChart(labels, values) {
  if (!labels.length) return;
  const ctx = document.getElementById("barChart");
  if (!ctx) return;
  new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Spent (€)", data: values,
        backgroundColor: "#6366f1cc", borderColor: "#6366f1",
        borderWidth: 1, borderRadius: 6
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` €${ctx.parsed.y.toFixed(2)}` } }
      },
      scales: {
        x: { ticks: { color: "#cdd6f4" }, grid: { color: "#313244" } },
        y: { ticks: { color: "#cdd6f4", callback: v => `€${v}` }, grid: { color: "#313244" } }
      }
    }
  });
}

function buildLineChart(dates, values) {
  if (!dates.length) return;
  const ctx = document.getElementById("lineChart");
  if (!ctx) return;
  new Chart(ctx, {
    type: "line",
    data: {
      labels: dates,
      datasets: [{
        label: "Balance (€)", data: values,
        borderColor: "#10b981", backgroundColor: "#10b98122",
        fill: true, tension: 0.3,
        pointRadius: dates.length > 60 ? 0 : 3, pointHoverRadius: 5
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` €${ctx.parsed.y.toFixed(2)}` } }
      },
      scales: {
        x: { ticks: { color: "#cdd6f4", maxTicksLimit: 10, maxRotation: 30 }, grid: { color: "#313244" } },
        y: { ticks: { color: "#cdd6f4", callback: v => `€${v}` }, grid: { color: "#313244" } }
      }
    }
  });
}

function buildCharts(pieLabels, pieValues, barLabels, barValues, lineDates, lineValues) {
  buildPieChart(pieLabels, pieValues);
  buildBarChart(barLabels, barValues);
  buildLineChart(lineDates, lineValues);
}

function initFilters() {
  const searchInput    = document.getElementById("searchInput");
  const categoryFilter = document.getElementById("categoryFilter");
  const typeFilter     = document.getElementById("typeFilter");
  const rows           = document.querySelectorAll(".tx-row");
  const noResults      = document.getElementById("noResults");
  const tableCount     = document.getElementById("tableCount");

  function applyFilters() {
    const search   = searchInput.value.toLowerCase();
    const category = categoryFilter.value;
    const type     = typeFilter.value;
    let visible = 0;
    rows.forEach(row => {
      const show = (!search || row.dataset.desc.includes(search))
                && (!category || row.dataset.category === category)
                && (!type     || row.dataset.type === type);
      row.style.display = show ? "" : "none";
      if (show) visible++;
    });
    noResults.style.display = visible === 0 ? "block" : "none";
    tableCount.textContent  = `Showing ${visible} of ${rows.length} transactions`;
  }

  searchInput.addEventListener("input", applyFilters);
  categoryFilter.addEventListener("change", applyFilters);
  typeFilter.addEventListener("change", applyFilters);
  tableCount.textContent = `Showing ${rows.length} of ${rows.length} transactions`;
}