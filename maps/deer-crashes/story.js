// THE STORY. This is the file to edit.
//
// Each { ... } block is one card, shown in this order.
//   title  the card's heading
//   text   what it says. Each line in quotes is a paragraph.
//   note   optional: smaller text at the end
//   show   what fills the screen:
//            'map'         the dot map
//            'sunset'      crashes by week and hour, with the sunset line
//            'november'    the same chart, with November evenings marked
//            'clock'       before and after the clock change
//            'unreported'  how few collisions are reported
//   month  for the map: 0 is all months, 1 is January, 12 is December,
//          and 'year' plays through every month as people scroll
//   view   for the map: 'state', 'corridor' or 'metro' (add places in VIEWS below)
//   outline  optional, for the map: true draws the seven busiest counties
//
// Move a block to reorder the story. Delete one to cut it. Keep the commas.

const STORY = [
  // 1. Why care?
  {
    title: 'When and where do deer crashes happen in Minnesota?',
    text: [
      'Each dot is a deer crash reported in Minnesota from 2016 through 2025. There were 10,785 total.',
      'In the first five of those years, 18 people died. Fifteen of them were on motorcycles.'
    ],
    note: 'Scroll to move through the months.',
    show: 'map', month: 0, view: 'state'
  },
  // 2. When?
  {
    title: 'Crashes peak in November',
    text: [
      'Crashes fall to their lowest point in August, then climb. November brings 2,186, more than four times the August total.',
      'It is the peak of deer breeding season, so deer are on the move.'
    ],
    show: 'map', month: 'year', view: 'state'
  },
  {
    title: 'The bright band is dusk',
    text: [
      'Each column is a week and each row is an hour. Brighter cells had more crashes.',
      'The evening band bends with the sunset all year: around 9 pm in June, around 5 pm in November. Nearly a third of all crashes happen in the two hours after sunset.'
    ],
    show: 'sunset'
  },
  // 3. The twist
  {
    title: 'When the clocks change',
    text: [
      'Daylight saving time ends in early November, so it gets dark an hour earlier.',
      'Between 5 and 6 pm, crashes jump from 25 in the two weeks before to 238 in the two weeks after. Across the whole day, they rise 24%. So there are more crashes, and many shift into rush hour.'
    ],
    note: 'Ten years combined. Breeding season peaks then too, so the clocks may not be the only cause.',
    show: 'clock'
  },
  // 4. Where?
  {
    title: 'Half the crashes are in 7 counties',
    text: ['Seven counties, from the Twin Cities to St. Cloud, hold 52% of the crashes on this map. They cover about 5% of Minnesota.'],
    show: 'map', month: 0, view: 'corridor', outline: true
  },
  // 5. Why there?
  {
    title: 'More deer, or more drivers?',
    text: [
      'Probably both. About half of Minnesotans live in these seven counties, so there are more drivers on the road.',
      'A University of Minnesota study for MnDOT compared roads across the state. Heavy traffic and high deer numbers were the strongest signs of a high-crash road.'
    ],
    show: 'map', month: 0, view: 'corridor', outline: true
  },
  // 6. What is missing?
  {
    title: 'Most collisions are not reported',
    text: [
      'The same study surveyed roads for deer carcasses, then compared them with the state’s records. On the roads they checked, they estimated that only about 1 in 10 was reported.',
      'Reports are also falling, from 1,295 in 2016 to 741 in 2025. The study saw a similar drop in earlier years and thinks fewer people reporting is more likely than fewer crashes.'
    ],
    show: 'unreported'
  },
  // 7. What now?
  {
    title: 'When to be cautious on the road',
    text: [
      'November, 5 to 8 pm. Those hours are 1% of the year, but they hold 8% of the reported deer crashes.',
      'What can you do? Slow down, use your high beams, and do not swerve for a deer.'
    ],
    show: 'november'
  }
];

// The last card, with the month slider.
const EXPLORE = {
  title: 'Explore the map',
  text: ['Pick a month and explore the crashes.'],
  show: 'map', view: 'state'
};

// Places the map can look: [[west, south], [east, north]]
const VIEWS = {
  state: [[-97.24, 43.5], [-89.48, 49.39]],
  corridor: [[-95.14, 44.47], [-92.73, 45.78]], // St. Cloud to the Twin Cities
  metro: [[-93.95, 44.6], [-92.7, 45.35]]
};
