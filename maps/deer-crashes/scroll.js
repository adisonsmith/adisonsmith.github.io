// Turns the cards in story.js into a scrolling story, and keeps the map and
// charts in step with the card on screen.

const byId = (id) => document.getElementById(id);
const isWide = () => window.innerWidth > 800;

// Keep the map clear of the cards (left, or bottom on phones) and the bars.
function mapPadding() {
  return isWide()
    ? { top: 24, bottom: 170, left: 500, right: 60 }
    : { top: 56, bottom: Math.round(window.innerHeight * 0.4) + 90, left: 16, right: 16 };
}

function add(parent, tag, text, className) {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  parent.append(element);
  return element;
}

function makeCard(step, index) {
  const section = add(byId('steps'), 'section', '', step.month === 'year' ? 'step year' : 'step');
  const card = add(section, 'div', '', 'card');
  add(card, index === 0 ? 'h1' : 'h2', step.title);
  for (const paragraph of step.text) add(card, 'p', paragraph);
  if (step.note) add(card, 'p', step.note, 'note');
  return { step, section, card };
}

const cards = STORY.map(makeCard);

// The last card gets the month slider.
const explore = makeCard(EXPLORE, STORY.length);
cards.push(explore);
const sliderLabel = add(explore.card, 'label', 'Month');
sliderLabel.htmlFor = 'month';
const slider = add(explore.card, 'input');
Object.assign(slider, { id: 'month', type: 'range', min: 0, max: 12, step: 1, value: 0 });

let storyMap = null; // set once the map has loaded
let shown = ''; // what is on screen now, so it is only redrawn when it changes
let shownView = 'state';

// Fade the illustrated unreported crashes in or out. See missing.js.
let missingOn = false;
function showMissing() {
  if (!storyMap || !storyMap.getLayer('missing-points')) return; // not ready yet
  storyMap.setPaintProperty('missing-points', 'circle-opacity', missingOn ? 0.45 : 0);
}

// Which card is on screen, and which month if the year is playing.
function findCard() {
  const line = window.innerHeight * 0.6;
  let current = cards[0];
  for (const item of cards) if (item.section.getBoundingClientRect().top <= line) current = item;

  let month = current === explore ? Number(slider.value) : current.step.month;
  if (month === 'year') {
    const box = current.section.getBoundingClientRect();
    const progress = (line - box.top) / (box.height - window.innerHeight * 0.3);
    month = Math.min(12, Math.max(1, Math.floor(progress * 12) + 1));
  }
  return { current, month };
}

function update(redraw = false) {
  const { current, month } = findCard();
  const key = `${cards.indexOf(current)}-${month}`;
  if (key === shown && !redraw) return;
  shown = key;

  const chart = CHARTS[current.step.show];
  byId('chart').classList.toggle('on', Boolean(chart));
  byId('tip').hidden = true;
  // Readers can only drag the map at the end, so it never traps their scroll.
  document.body.classList.toggle('exploring', current === explore);

  missingOn = Boolean(current.step.missing);
  showMissing();
  byId('missing-key').hidden = !missingOn;

  if (chart) {
    const svg = byId('chart').querySelector('svg');
    byId('county-table').hidden = !chart.table;
    svg.classList.toggle('off', Boolean(chart.table));
    if (chart.label) svg.setAttribute('aria-label', chart.label);
    chart.draw(svg);
    return;
  }

  // The map, its month label and the bars.
  const count = month ? CHART_DATA.months[month - 1] : CHART_DATA.months.reduce((a, b) => a + b);
  byId('month-name').textContent = month ? MONTHS[month - 1] : '2016 to 2025';
  byId('month-count').textContent = `${count.toLocaleString('en-US')} crashes${month ? ' over ten years' : ''}`;
  slider.setAttribute('aria-valuetext', month ? MONTHS[month - 1] : 'All months');
  drawBars(byId('bars'), month, current.step.month === 'year');
  // The counts are for the whole state, so hide them when the map is zoomed in.
  const statewide = current.step.view === 'state';
  byId('month-label').hidden = !statewide || missingOn;
  byId('bars').classList.toggle('on', statewide && !missingOn && current !== cards[0]);

  if (!storyMap) return;
  storyMap.setFilter('crash-points', month ? ['==', ['get', 'month'], month] : null);
  storyMap.setLayoutProperty('busy-counties', 'visibility', current.step.outline ? 'visible' : 'none');
  if (current.step.view !== shownView || redraw) {
    shownView = current.step.view;
    storyMap.fitBounds(VIEWS[shownView], { padding: mapPadding(), duration: redraw ? 0 : 2000 });
  }
}

// map.js calls this once the map has loaded and has the
// 'crash-points' and 'busy-counties' layers.
function startStory(map) {
  storyMap = map;
  update(true);
}

window.addEventListener('scroll', () => update(), { passive: true });
slider.addEventListener('input', () => update());

let width = window.innerWidth;
window.addEventListener('resize', () => {
  if (window.innerWidth === width) return; // a phone hiding its address bar
  width = window.innerWidth;
  update(true);
});

// Exact numbers when the pointer is over a chart.
byId('chart').addEventListener('pointermove', (event) => {
  const tip = byId('tip');
  const text = event.target.dataset.tip;
  tip.hidden = !text;
  if (!text) return;
  tip.textContent = text;
  tip.style.left = `${Math.min(event.clientX + 14, window.innerWidth - tip.offsetWidth - 8)}px`;
  tip.style.top = `${Math.max(8, event.clientY - 44)}px`;
});
byId('chart').addEventListener('pointerleave', () => { byId('tip').hidden = true; });

// The table at the end.
const total = CHART_DATA.months.reduce((a, b) => a + b);
CHART_DATA.months.forEach((count, i) => {
  const row = add(byId('month-table'), 'tr');
  add(row, 'td', MONTHS[i]);
  add(row, 'td', count.toLocaleString('en-US'));
  add(row, 'td', `${((count / total) * 100).toFixed(1)}%`);
});

update();
