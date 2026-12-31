################################################################################
##
## [ PROJ ] < Personal Website >
## [ FILE ] < make_home_figure.py >
## [ AUTH ] < Jeffrey Yo >
## [ INIT ] < 12/24/26 >
##
################################################################################

#Goal: This file draws the three charts that take turns on the home page: chronic
#absence, what community schools want help with, and residential moves. Rerun it
#only when the data changes. It needs nothing beyond Python itself.

################################################################################

# %% libraries
## ---------------------------
## libraries
## ---------------------------
import csv
import io
import statistics
import urllib.request

# %% directory paths
## ---------------------------
## directory paths
## ---------------------------
data_url = ("https://raw.githubusercontent.com/yjeffrey77/"
            "chronic-absence-explorer/main/docs/data/schools.csv")
moves_url = ("https://raw.githubusercontent.com/yjeffrey77/"
             "ecls-residential-mobility/main/output/results/regression_results.csv")

# %% helper functions
## ---------------------------
## helper functions
## ---------------------------


def read_csv(url):
    """Read a CSV from the web as a list of rows."""
    text = urllib.request.urlopen(url).read().decode("utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def save_chart(name, svg):
    """Save a chart as a file that index.qmd includes."""
    with open(name, "w", encoding="utf-8") as f:
        f.write("```{=html}\n" + svg + "\n```\n")


# %% load & inspect data
## ---------------------------
## load & inspect data
## ---------------------------
schools = read_csv(data_url)
print(len(schools), "schools")

#math results for the number of years with a move, from the imputed data and the
#models with all covariates
moves = [row for row in read_csv(moves_url)
         if row["term"] == "cum_moves" and row["mobility"] == "cumulative"
         and row["outcome"] == "math" and row["method"] == "Multiple imputation"
         and row["step"] == "+ All covariates"]
print(len(moves), "groups in the moves chart")

# %% Part 1 - Absence chart: count schools
## -----------------------------------------------------------------------------
## Part 1 - Absence Chart: Count Schools in Each Column
## -----------------------------------------------------------------------------

#each column is 2 points wide, and the last one holds everything from 50% up
BIN, LAST, PER_DOT = 2, 25, 25
all_counts, low_counts = [0] * (LAST + 1), [0] * (LAST + 1)

for school in schools:
    column = min(int(float(school["rate_y3"]) // BIN), LAST)
    all_counts[column] += 1
    #at least 5 points below similar schools in all three years (blank = a year
    #is missing, so the school can't count)
    if school["highest_gap"] and float(school["highest_gap"]) <= -5:
        low_counts[column] += 1

n_low = sum(low_counts)
median = statistics.median(float(s["rate_y3"]) for s in schools)
print(n_low, "consistently lower; median rate", median)

# %% Part 2 - Absence chart: draw the dots
## -----------------------------------------------------------------------------
## Part 2 - Absence Chart: Draw the Dots
## -----------------------------------------------------------------------------
STEP, R = 11, 4.3
tallest = max(round(n / PER_DOT) for n in all_counts)
width, base = (LAST + 1) * STEP + 20, tallest * STEP + 12

dots = []
for column, (n_all, n_lower) in enumerate(zip(all_counts, low_counts)):
    n_dots, n_marked = round(n_all / PER_DOT), round(n_lower / PER_DOT)
    for k in range(n_dots):
        kind = ' class="low"' if k < n_marked else ""
        dots.append(f'<circle{kind} cx="{10 + (column + .5) * STEP:g}" '
                    f'cy="{base - (k + .5) * STEP:g}" r="{R}"/>')

ticks = "".join(
    f'<text x="{10 + rate / BIN * STEP:g}" y="{base + 16}">{label}</text>'
    for rate, label in [(0, "0%"), (10, "10%"), (20, "20%"), (30, "30%"),
                        (40, "40%"), (50, "50%+")])

svg = (f'<svg class="dots" viewBox="0 0 {width} {base + 22}" role="img" '
       f'aria-label="Dot chart of chronic absence rates in {len(schools):,} California '
       f'schools. The middle school is at {median:.0f} percent.">'
       f'<line x1="10" x2="{width - 10}" y1="{base}" y2="{base}"/>'
       + "".join(dots) + ticks + "</svg>")

save_chart("_absence-dots.qmd", svg)

# %% Part 3 - Community schools chart
## -----------------------------------------------------------------------------
## Part 3 - Community Schools Chart
## -----------------------------------------------------------------------------

#top six answers, copied from "School priorities for technical assistance" on the
#Annual Progress Report site (uclacommschool.github.io/stac-apr-site)
priorities = [
    ("Keeping the work going", 49.0),
    ("Family and community engagement", 40.3),
    ("Tracking progress and collecting data", 31.7),
    ("Community-based learning", 30.9),
    ("Partnerships and coordination", 29.1),
    ("Integrated student supports", 24.6),
]

ROW, FULL = 50, 286 / 55
bars = []
for k, (label, percent) in enumerate(priorities):
    y, bar = 14 + k * ROW, percent * FULL
    kind = "bar low" if k == 0 else "bar"
    bars.append(f'<text class="label" x="10" y="{y}">{label}</text>'
                f'<rect class="{kind}" x="10" y="{y + 7}" width="{bar:.1f}" height="18" rx="2"/>'
                f'<text class="value" x="{16 + bar:.1f}" y="{y + 20.5}">{percent:.0f}%</text>')

save_chart("_school-priorities.qmd",
           '<svg class="dots" viewBox="0 0 306 312" role="img" aria-label="Bar chart of '
           "what community schools want help with. Keeping the work going is first, at "
           '49 percent.">' + "".join(bars) + "</svg>")

# %% Part 4 - Residential moves chart
## -----------------------------------------------------------------------------
## Part 4 - Residential Moves Chart
## -----------------------------------------------------------------------------
groups = ["All children", "Never low-income", "Sometimes low-income", "Always low-income"]
by_group = {row["sample"]: row for row in moves}


def x_place(sd):
    """Place a difference in SD units on a scale from -0.2 to 0.2."""
    return 153 + sd * 143 / 0.2


rows = []
for k, group in enumerate(groups):
    row, y = by_group[group], 46 + k * 62
    low, mid, high = (x_place(float(row[v])) for v in
                      ["conf_low_sd", "estimate_sd", "conf_high_sd"])
    kind = "low" if k == 0 else ""
    rows.append(f'<text class="label" x="10" y="{y - 18}">{group}</text>'
                f'<line class="range {kind}" x1="{low:.1f}" x2="{high:.1f}" y1="{y}" y2="{y}"/>'
                f'<circle class="{kind}" cx="{mid:.1f}" cy="{y}" r="6"/>')

ticks = "".join(f'<text x="{x_place(sd):.1f}" y="284">{label}</text>'
                for sd, label in [(-0.15, "lower scores"), (0, "no difference"),
                                  (0.15, "higher scores")])

save_chart("_moves.qmd",
           '<svg class="dots" viewBox="0 0 306 312" role="img" aria-label="Difference in '
           "5th-grade math scores for each year with a move, for four groups of children. "
           'All four ranges include zero.">'
           '<line class="zero" x1="153" x2="153" y1="12" y2="266"/>'
           + "".join(rows) + ticks.replace("<text", '<text class="mid"') + "</svg>")

## -----------------------------------------------------------------------------
## END SCRIPT
## -----------------------------------------------------------------------------
