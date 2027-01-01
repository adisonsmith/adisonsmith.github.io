// Each { ... } block is one card, shown in this order.
//   show   what fills the screen:
//            'map'         the dot map
//            'sunset'      crashes by week and hour, with the sunset line
//            'november'    the same chart, with November evenings marked
//            'clock'       before and after the clock change
//            'counties'    table of the counties with the most crashes
//            'unreported'  ten circles, one filled in (not used now)
//   month  for the map: 0 is all months, 1 is January, 12 is December,
//          and 'year' plays through every month as people scroll
//   view   for the map: 'state', 'corridor' or 'metro' (add places in VIEWS below)
//   outline  optional, for the map: true draws the seven busiest counties
//   missing  optional, for the map: true fades in the illustrated unreported crashes

const STORY = [
  // 1. Why care?
  {
    title: 'When and where do deer crashes happen in Minnesota?',
    text: [
      'Each dot is a deer-vehicle collision (DVC) reported in Minnesota from 2016 through 2025. There were 10,785 total.',
      'From 2016 through 2020, 18 people died. Fifteen of them were on motorcycles.'
    ],
    note: 'Scroll to move through the months.',
    show: 'map', month: 0, view: 'state'
  },
  // 2. When?
  {
    title: 'Crashes peak in November',
    text: [
      'Crashes fall to their lowest point in August, then climb. November has 2,186, more than four times the August total.',
      'It is the peak of deer breeding season, so they are much more mobile.'
    ],
    show: 'map', month: 'year', view: 'state'
  },
  {
    title: 'The bright bands are dawn and dusk',
    text: [
      'Each column is a week and each row is an hour. Brighter cells had more crashes.',
      'The evening band bends with the sunset all year: around 9 pm in June, around 5 pm in November. Nearly a third of all crashes happen in the two hours after sunset.'
    ],
    show: 'sunset'
  },
  // 3. The twist
  {
    title: 'Fall back',
    text: [
      'Daylight saving time ends in early November, so it gets dark an hour earlier.',
      'In the week before the change, 19 crashes happened between 5 and 6 pm. In the week after, 120 did.',
      'The total for the day didn’t clearly change, so the clocks seem to move crashes into rush hour, not add more.'
    ],
    note: 'Ten years combined. “About the data” explains how breeding season was accounted for.',
    show: 'clock'
  },
  // 4. Where?
  {
    title: 'Half the crashes are in 7 counties',
    text: ['Seven counties, from the Twin Cities to St. Cloud, hold 52% of the crashes on this map. They cover about 5% of Minnesota.'],
    show: 'map', month: 0, view: 'corridor', outline: true
  },
  {
    title: 'Which counties have the most crashes?',
    text: [
      'Stearns has the most, just ahead of Hennepin, which has almost eight times as many people.',
      'For every 10,000 residents, Sherburne has about 12 times as many crashes as Hennepin.'
    ],
    note: 'Yellow bars are the seven counties from the last map. Waseca’s high rate could be deer, traffic, or how crashes are reported.',
    show: 'counties'
  },
  // 5. Why there?
  {
    title: 'More deer, or more drivers?',
    text: [
      'Probably both. About half of Minnesotans live in these seven counties, so there are more drivers on the road.',
      'A University of Minnesota study for MnDOT compared roads across the state. Heavy traffic and high deer numbers were the strongest signs of a high-collision road.'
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
    note: 'The blue dots are an illustration, not real crash locations. Nine are placed at random near each reported crash.',
    show: 'map', month: 0, view: 'state', missing: true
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
