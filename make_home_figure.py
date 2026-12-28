################################################################################
##
## [ PROJ ] < Personal Website >
## [ FILE ] < make_home_figure.py >
## [ AUTH ] < Jeffrey Yo >
## [ INIT ] < 12/24/26 >
##
################################################################################

#Goal: This file draws the dot chart on the home page: chronic absence in
#California schools, from the data behind the Chronic Absence Explorer. Rerun it
#only when that data changes. It needs nothing beyond Python itself.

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
out_file = "_absence-dots.qmd"

# %% load & inspect data
## ---------------------------
## load & inspect data
## ---------------------------
text = urllib.request.urlopen(data_url).read().decode("utf-8")
schools = list(csv.DictReader(io.StringIO(text)))
print(len(schools), "schools")

# %% Part 1 - Count schools in each column
## -----------------------------------------------------------------------------
## Part 1 - Count schools in each column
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

# %% Part 2 - Draw the dots
## -----------------------------------------------------------------------------
## Part 2 - Draw the dots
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

# %% Part 3 - Save
## -----------------------------------------------------------------------------
## Part 3 - Save
## -----------------------------------------------------------------------------
with open(out_file, "w", encoding="utf-8") as f:
    f.write("```{=html}\n" + svg + "\n```\n")

## -----------------------------------------------------------------------------
## END SCRIPT
## -----------------------------------------------------------------------------
