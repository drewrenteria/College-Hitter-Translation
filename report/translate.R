# ---------------------------------------------------------------------------
# The translator. Give it a college line, get back what it has historically
# become at each professional level.
#
#   translate(iso = .285, bb = 13.4, k = 15.1, obp = .441, schedule = .82)
#
# schedule is the strength-of-schedule percentile, 0 to 1. Roughly .85 for an
# SEC or ACC slate, .50 for a mid-major, .15 for the bottom third.
# Fitted on drafted college hitters, 2012 to 2022, first substantial look at
# each level. The +/- column is the typical miss, and it is not small.
# ---------------------------------------------------------------------------

EQ <- read.csv("data/translation_equations.csv", stringsAsFactors = FALSE)

translate <- function(iso = NA, bb = NA, k = NA, obp = NA, schedule = 0.5,
                      levels = c("A", "A+", "AA", "AAA", "MLB")) {
  vals <- c(ISO = iso, `BB%` = bb, `K%` = k, OBP = obp)
  out <- data.frame(level = levels)
  for (tr in names(vals)) {
    if (is.na(vals[[tr]])) next
    col <- rep(NA_real_, length(levels))
    for (i in seq_along(levels)) {
      e <- EQ[EQ$trait == tr & EQ$level == levels[i], ]
      if (nrow(e) == 0) next
      v <- e$intercept + e$college_coef * vals[[tr]]
      adj <- e$schedule_adjusted
      if (isTRUE(adj) || identical(as.character(adj), "True") ||
          identical(as.character(adj), "TRUE")) v <- v + e$sos_coef * schedule
      col[i] <- v
    }
    out[[tr]] <- round(col, if (tr %in% c("ISO", "OBP")) 3 else 1)
  }
  out
}

# typical miss on any single projection, for the honesty column
miss <- function() {
  m <- EQ[EQ$level == "AA", c("trait", "rmse")]
  names(m) <- c("trait", "typical_miss_at_AA")
  m
}

if (sys.nframe() == 0) {
  cat("Example. A junior with real power in a power conference:\n\n")
  print(translate(iso = .285, bb = 13.4, k = 15.1, obp = .441, schedule = .82))
  cat("\nSame line in a bottom-third conference:\n\n")
  print(translate(iso = .285, bb = 13.4, k = 15.1, obp = .441, schedule = .15))
  cat("\nTypical miss on any one projection:\n\n")
  print(miss())
}
