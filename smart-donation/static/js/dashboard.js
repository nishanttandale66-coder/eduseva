document.addEventListener("DOMContentLoaded", () => {
  fetch("/api/analytics/summary")
    .then((res) => res.json())
    .then((data) => {
      if (data.error) return;
      document.getElementById("total_donations").textContent = data.total_donations;
      document.getElementById("avg_daily").textContent =
        data.average_daily_donations.toFixed(2);
      document.getElementById("top_category").textContent = data.top_category || "N/A";
      document.getElementById("total_beneficiaries").textContent =
        data.total_beneficiaries;
    })
    .catch((err) => console.error("Summary error", err));

  fetch("/api/analytics/trends")
    .then((res) => res.json())
    .then((data) => {
      if (data.error) return;
      const ctx = document.getElementById("trendChart").getContext("2d");
      // eslint-disable-next-line no-undef
      new Chart(ctx, {
        type: "line",
        data: {
          labels: data.dates,
          datasets: [
            {
              label: "Donations per Day",
              data: data.counts,
              borderColor: "#2a9d8f",
              fill: false,
            },
          ],
        },
        options: {
          responsive: true,
          scales: {
            y: { beginAtZero: true },
          },
        },
      });
    })
    .catch((err) => console.error("Trends error", err));

  fetch("/api/analytics/category_distribution")
    .then((res) => res.json())
    .then((data) => {
      if (data.error) return;
      const ctx2 = document.getElementById("categoryChart").getContext("2d");
      // eslint-disable-next-line no-undef
      new Chart(ctx2, {
        type: "pie",
        data: {
          labels: data.labels,
          datasets: [
            {
              data: data.values,
              backgroundColor: [
                "#264653",
                "#2a9d8f",
                "#e9c46a",
                "#f4a261",
                "#e76f51",
              ],
            },
          ],
        },
        options: { responsive: true },
      });
    })
    .catch((err) => console.error("Category error", err));
});

