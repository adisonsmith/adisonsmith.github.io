
## Trailheads (`trailheads.json`)

Trailhead names and popup details come from the **SHT trailheads** Sheet, which was filled from the
SHTA trail-section pages (superiorhiking.org/trail-sections). Each row also has the trail mile and
coordinates of its point on the map.

To update:

1. Edit the Sheet, then download it as CSV over `tools/trailheads.csv`.
2. Run `python build_trailheads.py` (writes `../trailheads.json`; rows without coordinates are skipped and listed).
3. Commit both files.

The map draws these with the same symbology as the Studio layer `sht-trailheads-1`, which it hides.
SHTA trailhead names are also used to match trail-condition sections to the trail.
