[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/yddh789/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/yddh789/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# THE WORLD TODAY — Sunday 29 November 2026

A newspaper front page of world news for Sunday 29 November 2026, generated
as a single 1024x1024 PNG. All six stories are from Saturday 28 November
2026 and were verified against wire reporting before the page was drawn.

## Run it

```sh
python3 main.py
```

Output: `output/29-nov-2026-news.png` (1024x1024, RGB).

The program uses only the Python standard library (`zlib`, `struct`,
`math`, `os`): it encodes the PNG itself and draws every letter with an
embedded 5x7 bitmap font. No Pillow, no system fonts, no network access.
Running it twice produces byte-identical output.

## The six stories

1. **UKRAINE (lead)** — Russia launches 162 drones in one night; Ukraine
   says it shot down or jammed 141. Moscow claims 1,246 Ukrainian drones
   downed, including more than 400 headed for the capital (that figure was
   not independently verified). Twelve people were killed in the exchanges.
   Sources: Ukrainian air force / Russian defence ministry statements via
   wire reports.
2. **RIYADH** — Saudi air defences intercept a Houthi cruise missile aimed
   at Riyadh, the third weapon fired at Saudi Arabia in 72 hours.
   Source: Saudi defence statements via wire reports.
3. **ISRAEL** — Netanyahu proposes that Eizenkot, a rival of his rival
   Gantz, serve as prime minister first in a unity government, warning of
   an existential danger. Source: Israeli press / wire reports.
4. **TAIWAN** — Voters in 22 counties and cities vote in local elections
   and in a referendum on scrapping the nuclear-free homeland policy, as
   mainland China sends 33 warplanes and eight warships around the island.
   Source: Taiwan election authorities / defence ministry via wire reports.
5. **USA** — Regulators close United Fidelity Bank of Indiana (6 billion
   dollars in assets), the biggest US bank failure in three years. First
   Citizens Bank will take over its assets and deposits. Source: US
   regulators / FDIC via wire reports.
6. **AFGHANISTAN** — A mining explosives store beside a secondary school in
   Asadabad, Kunar province, explodes, killing seven students and injuring
   as many as 99 people. Source: local officials via wire reports.

## Layout

Masthead and date, lead story with an illustration (night sky over Kyiv),
then five more stories in two columns, a "THE DAY IN NUMBERS" box, and a
source line at the foot of the page.
