// Draws the charts. Each function fills the <svg> it is given.

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
  'August', 'September', 'October', 'November', 'December'];
const BRIGHT = '#ffd27a';

function hourName(hour) {
  const h = (hour + 24) % 24;
  if (h === 0) return 'midnight';
  if (h === 12) return 'noon';
  return h < 12 ? `${h} am` : `${h - 12} pm`;
}

// Dark gray to pale yellow, for t from 0 to 1.
function heatColor(t) {
  const stops = [[38, 38, 44], [150, 116, 66], [255, 222, 150]];
  const [from, to, part] = t < 0.5 ? [stops[0], stops[1], t * 2] : [stops[1], stops[2], t * 2 - 1];
  return `rgb(${from.map((v, i) => Math.round(v + (to[i] - v) * part))})`;
}

// Weeks across, hours down (noon at the top, so the evening sits in the middle).
function drawSunset(svg, markNovember) {
  const W = svg.clientWidth, H = svg.clientHeight;
  const left = 66, top = 34, right = 6, bottom = 34;
  const cw = (W - left - right) / 52, ch = (H - top - bottom) / 24;
  const dayX = (day) => left + (day / 366) * (W - left - right);
  const hourY = (hour) => top + ((hour + 12) % 24) * ch;
  let out = '';

  CHART_DATA.grid.forEach((week, w) => week.forEach((count, h) => {
    const start = new Date(2024, 0, 1 + w * 7);
    const inside = w >= 43 && w <= 47 && h >= 5 && h < 8;
    out += `<rect x="${left + w * cw}" y="${top + h * ch}" width="${Math.max(1, cw - 1)}" height="${Math.max(1, ch - 1)}"
      fill="${heatColor(Math.min(1, (count / 70) ** 0.8))}" opacity="${markNovember && !inside ? 0.3 : 1}"
      data-tip="Week of ${MONTHS[start.getMonth()].slice(0, 3)} ${start.getDate()}, ${hourName(h + 12)}: ${count} crash${count === 1 ? '' : 'es'}"/>`;
  }));

  for (let h = 0; h <= 24; h += 3) out += `<text x="${left - 8}" y="${top + h * ch + 5}" text-anchor="end">${hourName(h + 12)}</text>`;
  for (let m = 0; m < 12; m += W > 560 ? 1 : 2) {
    const day = (new Date(2024, m, 1, 12) - new Date(2024, 0, 1, 12)) / 864e5;
    out += `<text x="${dayX(day)}" y="${H - 10}">${MONTHS[m].slice(0, 3)}</text>`;
  }

  for (const [times, name, shift] of [[CHART_DATA.sunset, 'Sunset', -10], [CHART_DATA.sunrise, 'Sunrise', 22]]) {
    const path = times.map((hour, day) => `${day ? 'L' : 'M'}${dayX(day)},${hourY(hour)}`).join('');
    out += `<path d="${path}" fill="none" stroke="#111" stroke-width="5"/><path d="${path}" fill="none" stroke="#ff7a59" stroke-width="2"/>`;
    if (!markNovember) out += `<text class="strong" text-anchor="middle" x="${dayX(172)}" y="${hourY(times[172]) + shift}">${name}</text>`;
  }

  out += `<text x="${left}" y="18">Fewer</text>`;
  [0, 0.25, 0.5, 0.75, 1].forEach((t, i) => {
    out += `<rect x="${left + 46 + i * 22}" y="6" width="20" height="14" fill="${heatColor(t)}"/>`;
  });
  out += `<text x="${left + 164}" y="18">More crashes</text>`;

  if (markNovember) {
    const x1 = dayX(305), x2 = dayX(335);
    out += `<rect x="${x1}" y="${top + 5 * ch}" width="${x2 - x1}" height="${3 * ch}" fill="none" stroke="#fff" stroke-width="2"/>
      <text class="strong" x="${x2}" y="${top + 8 * ch + 20}" text-anchor="end">November, 5 to 8 pm</text>`;
  }
  svg.innerHTML = out;
}

function drawClock(svg) {
  const W = svg.clientWidth, H = svg.clientHeight, half = H / 2;
  const hours = [14, 15, 16, 17, 18, 19, 20, 21, 22, 23];
  const biggest = Math.max(...CHART_DATA.before, ...CHART_DATA.after);
  const cw = W / hours.length;
  let out = '';
  [[CHART_DATA.before, 'Two weeks before the clocks change'], [CHART_DATA.after, 'Two weeks after']].forEach(([counts, title], row) => {
    const base = row * half + half - 34, tallest = half - 88;
    out += `<text class="strong" x="2" y="${row * half + 20}">${title}</text><line x1="0" x2="${W}" y1="${base}" y2="${base}" stroke="#555"/>`;
    hours.forEach((hour, i) => {
      const height = (counts[hour] / biggest) * tallest, x = i * cw, five = hour === 17;
      out += `<rect x="${x + 2}" y="${base - height}" width="${cw - 4}" height="${height}" fill="${five ? BRIGHT : '#7c7c86'}"/>
        <rect x="${x}" y="${base - tallest}" width="${cw}" height="${tallest}" fill="transparent" data-tip="${hourName(hour)} to ${hourName(hour + 1)}: ${counts[hour]} crashes"/>`;
      if (five) out += `<text class="strong" x="${x + cw / 2}" y="${base - height - 8}" text-anchor="middle">${counts[hour]}</text>`;
      if (W > 560 || i % 2) out += `<text x="${x + cw / 2}" y="${base + 20}" text-anchor="middle">${hourName(hour)}</text>`;
    });
  });
  svg.innerHTML = out;
}

// The study's average: about 1 in 10 collisions reported (MnDOT 2023-38, summary).
function drawUnreported(svg) {
  const W = svg.clientWidth, H = svg.clientHeight, dots = 10, columns = 5, rows = dots / columns;
  const size = Math.min(W / columns, (H - 60) / rows);
  const left = (W - columns * size) / 2, top = (H - 60 - rows * size) / 2;
  let out = '';
  for (let i = 0; i < dots; i++) {
    out += `<circle cx="${left + ((i % columns) + 0.5) * size}" cy="${top + (Math.floor(i / columns) + 0.5) * size}" r="${size * 0.32}"
      fill="${i ? 'none' : BRIGHT}" stroke="${i ? '#7c7c86' : BRIGHT}" stroke-width="2"/>`;
  }
  out += `<text class="strong" x="${W / 2}" y="${top + rows * size + 26}" text-anchor="middle">About 1 in 10 collisions is reported</text>`;
  svg.innerHTML = out;
}

// Table of the counties with the most crashes. Change TOP_COUNTIES to show more or fewer.
const TOP_COUNTIES = 15;

function drawCounties() {
  const seven = BUSY_COUNTIES.features.map((county) => county.properties.name);
  const rows = COUNTY_DATA.slice(0, TOP_COUNTIES);
  const most = rows[0][1];
  document.querySelector('#county-table tbody').innerHTML = rows.map(([name, crashes, residents], i) => `
    <tr class="${seven.includes(name) ? 'seven' : ''}">
      <td>${i + 1}</td>
      <th scope="row">${name}</th>
      <td class="bar-cell"><i style="width:${(crashes / most) * 100}%"></i></td>
      <td>${crashes.toLocaleString('en-US')}</td>
      <td>${(crashes / residents * 10000 / 10).toFixed(1)}</td>
    </tr>`).join('');
}

const CHARTS = {
  counties: { draw: drawCounties, table: true },
  sunset: { draw: (svg) => drawSunset(svg, false), label: 'Crashes by week and hour, with sunset and sunrise lines' },
  november: { draw: (svg) => drawSunset(svg, true), label: 'Crashes by week and hour, with November from 5 to 8 pm marked' },
  clock: { draw: drawClock, label: 'Crashes by hour in the two weeks before and after the November clock change' },
  unreported: { draw: drawUnreported, label: 'Ten dots with one filled in: about 1 in 10 collisions is reported' }
};

// The twelve bars under the map. While the year plays, later months stay empty.
function drawBars(box, month, playing) {
  const biggest = Math.max(...CHART_DATA.months);
  box.innerHTML = CHART_DATA.months.map((count, i) => {
    const now = i + 1 === month, hidden = playing && i + 1 > month;
    const number = now ? count.toLocaleString('en-US') : '';
    return `<div class="${now ? 'now' : ''}">${number}<i style="height:${hidden ? 2 : (count / biggest) * (box.clientHeight - 48)}px"></i>${MONTHS[i].slice(0, window.innerWidth > 800 ? 3 : 1)}</div>`;
  }).join('');
}
