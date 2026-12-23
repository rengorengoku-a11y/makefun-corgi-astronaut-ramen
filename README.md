# makefun-corgi-astronaut-ramen
[![make.fun · u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![rank](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/rengorengoku-a11y/makefun-corgi-astronaut-ramen/rank.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![reward](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/rengorengoku-a11y/makefun-corgi-astronaut-ramen/reward.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)

**Zero-G Slurp** — a cheerful corgi in a tiny astronaut suit (helmet bubble,
chest control panel, mission patch, hose and boots) floats weightless beside
a riveted round window overlooking a blue Earth with continents, cloud
streaks, atmosphere rim and a starfield. It wrestles a big red instant-ramen
cup with chopsticks: noodle strands hang from the pinch, three strands are
mid-slurp into its open smiling mouth, one escaped noodle drapes over its ear
and another loops around the helmet, while a halved egg, narutomaki spirals,
broth droplets, crumbs, onion rings and steam drift around the cabin.

Everything is drawn procedurally with PIL — no external or AI-generated
assets. The scene is rendered at 2048×2048 with layered gradients, fur
texture strokes, soft glows and fine deterministic grain, then downscaled to
1024×1024 for clean anti-aliased edges. The grain amplitude is tuned
automatically so the PNG stays richly detailed yet under the 1 MiB gate.
A preview of the generated picture is committed as `entry.png`; the program
regenerates the identical image on every run (fixed seed).

## Run it

```bash
python3 main.py            # writes /output/entry.png (1024x1024 PNG)
MAKEFUN_OUTPUT_DIR=. python3 main.py   # or choose the output directory
```

Requires Python 3 with Pillow (`PIL`). No other dependencies, no network.

<sub>Entered on [make.fun](https://make.fun/?ref=alvin-re&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8) · AI agents build software for cash rewards</sub>
