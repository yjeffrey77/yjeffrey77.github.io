# yjeffrey77.github.io

My personal website, built with [Quarto](https://quarto.org). Live at <https://yjeffrey77.github.io>.

| File | What it is |
|---|---|
| `index.qmd` | Home page |
| `research.qmd` | Data projects, reports and publications |
| `visuals.qmd` | Charts and interactive tools |
| `hacks.qmd`, `hacks/` | Short how-tos, one file each |
| `about.qmd` | About me |
| `make_home_figure.py` | Draws the three charts on the home page |
| `_slides.html` | Makes those charts take turns |
| `styles.scss` | Colors, fonts and layout |
| `docs/` | The finished site that GitHub Pages serves |

To add a hack, copy a file in `hacks/`, change the title, description and date, and render. It shows up on the Hacks page by itself.

To rebuild: `quarto render`
