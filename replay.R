# Regenerate the event times of four Kaplan-Meier source-data sheets of PMC13261139 in base R.
# For each sheet: set.seed(seed), then one runif(n, lo, hi) call per block, in order; the draws are the
# rows with Status 1, in sheet order. Exits non-zero on any mismatch. Same recipe as replay.py.

pub <- read.csv("PMC13261139-km-survival-months.csv", stringsAsFactors = FALSE)

# sheet = list(seed, offset, width, intervals k, counts n)
spec <- list(
  "Figure 3J" = list(2025, 0.1, 11.8, c(0,1,2,3,4,1,2,3,4),       c(7,15,15,12,7,7,14,17,6)),
  "Figure 3K" = list(888,  0.1, 11.8, c(0,1,2,3,4,0,1,2,3,4),     c(7,18,22,16,13,2,2,10,10,7)),
  "Figure 4H" = list(999,  0.5, 11.0, c(0,1,2,3,4,0,1,2,3,4),     c(3,32,40,23,5,1,10,11,13,13)),
  "Figure 4I" = list(777,  0.1, 11.8, c(0,1,2,3,4,1,2,3,4),       c(5,16,19,22,6,8,9,13,8))
)

tot_ok <- 0; tot_n <- 0
for (sheet in names(spec)) {
  s <- spec[[sheet]]
  set.seed(s[[1]])
  gen <- c()
  for (i in seq_along(s[[4]])) {
    lo <- 12 * s[[4]][i] + s[[2]]
    gen <- c(gen, runif(s[[5]][i], lo, lo + s[[3]]))
  }
  p <- pub[pub$sheet == sheet & pub$Status == 1, ]
  if (length(gen) != nrow(p)) stop(sprintf("%s: %d draws but %d event rows", sheet, length(gen), nrow(p)))
  ok <- sum(abs(p$Months - gen) <= 0.005 + 1e-9)
  cat(sprintf("%s (seed %d): %d of %d event times reproduced\n", sheet, s[[1]], ok, length(gen)))
  tot_ok <- tot_ok + ok; tot_n <- tot_n + length(gen)
}
cat(sprintf("\n%d of %d event times reproduced in R.\n", tot_ok, tot_n))
if (tot_ok != tot_n) quit(status = 1)
