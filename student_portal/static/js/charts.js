document.addEventListener('DOMContentLoaded', function(){
  const ctx = document.getElementById('classChart')?.getContext('2d');
  if (!ctx) return;

  fetch('/api/stats')
    .then(r => r.json())
    .then(data => {
      const labels = Object.keys(data.counts || {});
      const counts = Object.values(data.counts || {});
      const averages = Object.values(data.averages || {});

      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: labels,
          datasets: [{
            label: 'Students per class',
            data: counts,
            backgroundColor: 'rgba(255, 215, 0, 0.9)'
          },{
            label: 'Avg marks',
            data: averages,
            backgroundColor: 'rgba(66, 135, 245, 0.9)'
          }]
        },
        options: {
          responsive: true,
          scales: {
            y: { beginAtZero: true }
          }
        }
      });
    })
    .catch(err => console.error('Chart load error', err));
});
