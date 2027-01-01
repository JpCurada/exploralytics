// Swap the image of a chart for the interactive version when a reader asks for it
(function () {
  const base = new URL('interactive/', document.currentScript.src);
  const loading = {};

  function load(file) {
    loading[file] = loading[file] || new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = new URL(file, base);
      script.onload = resolve;
      script.onerror = () => {
        delete loading[file];
        reject(new Error(file));
      };
      document.head.append(script);
    });
    return loading[file];
  }

  async function show(figure, button, status) {
    const name = figure.dataset.chart;
    const plate = figure.querySelector('.chart-plate');
    if (button.getAttribute('aria-disabled') === 'true') return;
    button.setAttribute('aria-disabled', 'true'); // Unlike `disabled`, keeps the keyboard focus here
    status.textContent = window.Plotly ? 'Loading the chart…' : 'Loading the chart. The first one takes about 5 MB…';
    try {
      await Promise.all([load('plotly.js'), load(name + '.js')]);
      const { data, layout } = window.tourCharts[name];
      const chart = document.createElement('div');
      await window.Plotly.newPlot(chart, data, layout, { displaylogo: false });
      plate.replaceChildren(chart);
      plate.tabIndex = 0; // Wider than small screens, so it scrolls
      plate.setAttribute('role', 'region');
      plate.setAttribute('aria-label', 'Interactive chart: ' + figure.dataset.label);
      if (document.activeElement === button) plate.focus({ preventScroll: true });
      button.hidden = true;
      status.textContent = matchMedia('(hover: none)').matches
        ? 'Tap a point for its value. Swipe sideways to see the rest.'
        : 'Hover for values, drag to zoom, double-click to reset.';
    } catch (error) {
      button.removeAttribute('aria-disabled');
      status.textContent = 'The chart did not load. Check your connection and try again.';
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    for (const figure of document.querySelectorAll('figure.chart')) {
      const button = figure.querySelector('.chart-button');
      button.hidden = false;
      button.addEventListener('click', () => show(figure, button, figure.querySelector('.chart-status')));
    }
  });
})();
