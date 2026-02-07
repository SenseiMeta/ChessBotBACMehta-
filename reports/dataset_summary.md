# Dataset summary

## Games (games_clean.parquet)
- Number of games parsed: **20058**
- W/D/L: white=10001, black=9107, draw=950
- Plies per game: min=1, max=349, mean=60.5
- White rating: min=784, max=2700, mean=1597
- Black rating: min=789, max=2723, mean=1589
- Top 20 openings (ECO):
  - A00: 1007
  - C00: 844
  - D00: 739
  - B01: 716
  - C41: 691
  - C20: 675
  - A40: 618
  - B00: 611
  - B20: 567
  - C50: 538
  - C40: 446
  - D02: 434
  - C44: 375
  - C42: 327
  - C55: 312
  - B07: 304
  - A04: 285
  - C45: 284
  - C02: 277
  - C46: 267

## Examples (examples_all.parquet)
- Total examples: **1212809**
- Unique games: **19096**
- Ply in game: min=0, max=348

## Splits (by game, no overlap)
- Train: 970585 examples, 15276 games
- Val:   122239 examples, 1909 games
- Test:  119985 examples, 1911 games
- Overlap check: 0 overlapping game_ids (should be 0)
