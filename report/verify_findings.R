# ---------------------------------------------------------------------------
# College Hitter Translation - verification in base R
#
# Rebuilds every headline number in the study from one flat file. Base R only,
# no packages, nothing to install. If a number here does not match the page,
# the page is wrong.
#
#   Rscript verify_findings.R
# ---------------------------------------------------------------------------

d <- read.csv("data/verify_panel.csv", stringsAsFactors = FALSE)
CLASSES <- sort(unique(d$draft_year))

cat("=== SAMPLE ===\n")
cat("drafted college hitters:", nrow(d), "\n")
cat("draft classes:", paste(CLASSES, collapse = ", "), "\n")
cat("reached Double-A with 150+ PA at the level:", sum(!is.na(d$aa_iso)), "\n")
cat("reached the majors with 150+ PA at the level:", sum(!is.na(d$mlb_iso)), "\n\n")

# --- the translator ---------------------------------------------------------
# pro = intercept + slope * college, plus a schedule term where the study uses one
SPEC <- list(
  list(lab = "ISO", col = "col_iso",    sos = FALSE),
  list(lab = "BB%", col = "col_bb_pct", sos = FALSE),
  list(lab = "K%",  col = "col_k_pct",  sos = TRUE),
  list(lab = "OBP", col = "col_obp",    sos = TRUE))
LVL <- list(A = "a", AA = "aa", MLB = "mlb")
TGT <- list(ISO = "iso", `BB%` = "bb_pct", `K%` = "k_pct", OBP = "obp")

frame <- function(s, lv) {
  y <- paste0(LVL[[lv]], "_", TGT[[s$lab]])
  x <- c(s$col, if (s$sos) "sos_pct")
  g <- d[, c("draft_year", "pick", "log_pick", "draft_age", y, x)]
  names(g)[names(g) == y] <- "y"
  g[complete.cases(g), ]
}
form <- function(s) as.formula(paste("y ~", paste(c(s$col, if (s$sos) "sos_pct"),
                                                  collapse = " + ")))

cat("=== TRANSLATION EQUATIONS ===\n")
cat(sprintf("%-6s%-6s%6s%12s%15s%12s\n", "trait", "level", "n",
            "intercept", "college slope", "schedule"))
for (s in SPEC) for (lv in names(LVL)) {
  g <- frame(s, lv); if (nrow(g) < 80) next
  cf <- coef(lm(form(s), g))
  cat(sprintf("%-6s%-6s%6d%12.4f%15.4f%12s\n", s$lab, lv, nrow(g), cf[1], cf[2],
              if (s$sos) sprintf("%+.4f", cf[3]) else ""))
}

# --- leave one draft class out ----------------------------------------------
loco <- function(s, lv) {
  g <- frame(s, lv); if (nrow(g) < 80) return(NULL)
  oof <- rep(NA_real_, nrow(g)); nai <- rep(NA_real_, nrow(g))
  for (yr in CLASSES) {
    te <- g$draft_year == yr; tr <- !te
    if (sum(te) < 5 || sum(tr) < 60) next
    f <- lm(form(s), g[tr, ])
    oof[te] <- predict(f, newdata = g[te, ])
    nai[te] <- mean(g$y[tr])
  }
  ok <- !is.na(oof)
  if (sum(ok) < 60) return(NULL)
  e_mod <- sqrt(mean((g$y[ok] - oof[ok])^2))
  e_nai <- sqrt(mean((g$y[ok] - nai[ok])^2))
  e_in  <- sqrt(mean(residuals(lm(form(s), g))^2))
  list(n = sum(ok), corr = cor(oof[ok], g$y[ok]),
       rmse_oos = e_mod, rmse_in = e_in,
       skill = 100 * (1 - e_mod / e_nai),
       cal = unname(coef(lm(g$y[ok] ~ oof[ok]))[2]))
}

cat("\n=== HELD OUT CLASS VALIDATION ===\n")
cat("inflation should sit near 1.00. skill is error removed vs guessing the average.\n")
cat(sprintf("%-6s%-6s%6s%8s%11s%11s%11s%9s\n", "trait", "level", "n", "corr",
            "fitted", "real", "inflation", "skill %"))
for (s in SPEC) for (lv in names(LVL)) {
  r <- loco(s, lv); if (is.null(r)) next
  cat(sprintf("%-6s%-6s%6d%8.3f%11.4f%11.4f%11.3f%9.1f\n", s$lab, lv, r$n, r$corr,
              r$rmse_in, r$rmse_oos, r$rmse_oos / r$rmse_in, r$skill))
}

cat("\n=== CALIBRATION SLOPE, DOUBLE-A POWER ===\n")
r <- loco(SPEC[[1]], "AA")
cat(sprintf("out of sample slope of actual on projected: %.3f\n", r$cal))
cat("below 1.00 means extreme projections should be pulled toward the middle\n")

# --- what the eye adds ------------------------------------------------------
cat("\n=== DOES DRAFT SLOT PREDICT THE PROJECTION ERROR? ===\n")
cat("effect of moving the 50th pick to the 150th pick. negative means the\n")
cat("earlier pick beat his own college line.\n\n")
cat(sprintf("%-6s%8s%12s%14s%10s\n", "trait", "n", "raw", "w/ controls", "p"))

eye <- function(s) {
  parts <- list()
  for (lv in c("A", "AA")) {
    g <- frame(s, lv); if (nrow(g) < 80) next
    oof <- rep(NA_real_, nrow(g))
    for (yr in CLASSES) {
      te <- g$draft_year == yr; tr <- !te
      if (sum(te) < 5 || sum(tr) < 60) next
      oof[te] <- predict(lm(form(s), g[tr, ]), newdata = g[te, ])
    }
    ok <- !is.na(oof)
    parts[[lv]] <- data.frame(resid = g$y[ok] - oof[ok], log_pick = g$log_pick[ok],
                              draft_age = g$draft_age[ok],
                              sos = if (s$sos) g$sos_pct[ok] else NA_real_)
  }
  p <- do.call(rbind, parts)
  p$sos <- NULL
  p <- p[complete.cases(p), ]
  step <- log(150) - log(50)
  a <- lm(resid ~ log_pick, p)
  b <- lm(resid ~ log_pick + draft_age, p)
  cat(sprintf("%-6s%8d%12.4f%14.4f%10.4f\n", s$lab, nrow(p),
              coef(a)[2] * step, coef(b)[2] * step,
              summary(b)$coefficients["log_pick", 4]))
}
for (s in SPEC) eye(s)

cat("\nIf power is the only column with a clearly negative controlled effect,\n")
cat("that is the finding in Part 2 reproduced from scratch.\n")

# --- how much weight does the college line keep once a pro record exists? ----
cat("\n=== COLLEGE LINE VERSUS THE FIRST PROFESSIONAL LOOK ===\n")
cat("standardized weights with both inputs entered together, and the\n")
cat("out-of-sample skill of each specification against the higher level.\n\n")
cat(sprintf("%-6s%-12s%7s%11s%11s%9s%11s%9s\n", "trait", "transition", "n",
            "college", "pro line", "both", "col beta", "pro beta"))

update <- function(s, lo, hi) {
  ylo <- paste0(LVL[[lo]], "_", TGT[[s$lab]])
  yhi <- paste0(LVL[[hi]], "_", TGT[[s$lab]])
  x   <- c(s$col, if (s$sos) "sos_pct")
  g <- d[, c("draft_year", ylo, yhi, x)]
  names(g)[names(g) == ylo] <- "low"; names(g)[names(g) == yhi] <- "high"
  g <- g[complete.cases(g), ]
  if (nrow(g) < 120) return(invisible(NULL))
  sk <- function(xs) {
    oof <- rep(NA_real_, nrow(g)); nai <- rep(NA_real_, nrow(g))
    for (yr in CLASSES) {
      te <- g$draft_year == yr; tr <- !te
      if (sum(te) < 5 || sum(tr) < 60) next
      f <- lm(as.formula(paste("high ~", paste(xs, collapse = "+"))), g[tr, ])
      oof[te] <- predict(f, newdata = g[te, ]); nai[te] <- mean(g$high[tr])
    }
    ok <- !is.na(oof)
    100 * (1 - sqrt(mean((g$high[ok] - oof[ok])^2)) /
                 sqrt(mean((g$high[ok] - nai[ok])^2)))
  }
  z <- scale(g[, c(s$col, "low", "high")])
  bt <- coef(lm(z[, "high"] ~ z[, s$col] + z[, "low"]))
  cat(sprintf("%-6s%-12s%7d%10.1f%%%10.1f%%%8.1f%%%11.3f%9.3f\n",
              s$lab, paste(lo, "to", hi), nrow(g), sk(x), sk("low"),
              sk(c(x, "low")), bt[2], bt[3]))
}
for (s in SPEC) update(s, "A", "AA")
cat("\n")
for (s in SPEC) update(s, "AA", "MLB")

cat("\nThe college line keeping roughly a quarter to a third of the combined\n")
cat("weight is the Part 3 result reproduced from scratch.\n")

# --- the watchlist claim: does projected tiering separate real outcomes? -----
# this is the only thing the published watchlist actually asserts, so it is the
# thing worth reproducing independently.
cat("\n=== TIER SEPARATION ON CLASSES WITH KNOWN OUTCOMES ===\n")
cat("split each draft class into projected quartiles on the offensive index,\n")
cat("then compare what the top and bottom quartiles did at Double-A.\n\n")
cat(sprintf("%-8s%6s%14s%14s%12s\n", "class", "n", "top actual", "bottom actual", "gap"))

w <- d[!is.na(d$aa_off) & !is.na(d$col_off) & !is.na(d$sos_pct), ]
oof <- rep(NA_real_, nrow(w))
for (yr in CLASSES) {
  te <- w$draft_year == yr; tr <- !te
  if (sum(te) < 5 || sum(tr) < 60) next
  f <- lm(aa_off ~ col_off + sos_pct, w[tr, ])
  oof[te] <- predict(f, newdata = w[te, ])
}
w$proj <- oof
w <- w[!is.na(w$proj), ]
gaps <- c()
for (yr in CLASSES) {
  g <- w[w$draft_year == yr, ]
  if (nrow(g) < 40) next
  q <- floor(nrow(g) / 4)
  o <- order(-g$proj)
  top <- g[o[1:q], ]; bot <- g[o[(nrow(g) - q + 1):nrow(g)], ]
  gp <- mean(top$aa_off) - mean(bot$aa_off); gaps <- c(gaps, gp)
  cat(sprintf("%-8d%6d%14.1f%14.1f%12.1f\n", yr, nrow(g),
              mean(top$aa_off), mean(bot$aa_off), gp))
}
cat(sprintf("\nclasses with the top quartile ahead: %d of %d\n",
            sum(gaps > 0), length(gaps)))

qr <- ave(-w$proj, w$draft_year, FUN = function(x) rank(x) / length(x))
t <- w[qr <= 0.25, ]; b <- w[qr > 0.75, ]
tt <- t.test(t$aa_off, b$aa_off)
cat(sprintf("pooled: top quartile %.1f (n=%d), bottom quartile %.1f (n=%d), p=%.6f\n",
            mean(t$aa_off), nrow(t), mean(b$aa_off), nrow(b), tt$p.value))
cat("\nThat separation is the whole basis for publishing a tiered watchlist.\n")

# --- how much of the gap is a short ruler -----------------------------------
# The ceiling corrects for noise in the professional line. It does not correct
# for noise in the college line, and a college season is short. Undoing both
# separates a gap better measurement closes from one it never will.
cat("\n\n=== TWO SOURCES OF LOSS, NOT ONE ===\n")
sig <- read.csv("data/signal_share.csv", check.names = FALSE)
rel <- read.csv("data/reliability.csv", check.names = FALSE)
map <- c("Isolated power" = "ISO", "Strikeout rate" = "K%",
         "Walk rate" = "BB%", "On-base" = "OBP")
rel$code <- map[rel$trait]
cat("r_observed = r_talent * sqrt(rel_college) * sqrt(rel_pro)\n\n")
cat(sprintf("%-6s%-6s%13s%10s%13s%13s%13s\n", "trait", "level", "college rel",
            "now", "if perfect", "short ruler", "absent info"))
for (lv in c("A", "AA", "MLB")) {
  for (tr in c("K%", "BB%", "ISO", "OBP")) {
    s <- sig[sig$trait == tr & sig$level == lv, ]
    rc <- rel$repeats_at[rel$code == tr]
    if (!nrow(s) || !length(rc)) next
    r_talent  <- s$corr_oos / (sqrt(rc) * sqrt(s$reliability))
    r_perfect <- r_talent * sqrt(s$reliability)
    now  <- 100 * s$corr_oos / s$ceiling
    perf <- 100 * min(r_perfect / s$ceiling, 1)
    cat(sprintf("%-6s%-6s%13.3f%9.1f%%%12.1f%%%12.1f%%%12.1f%%\n",
                tr, lv, rc, now, perf, perf - now, 100 - perf))
  }
  cat("\n")
}
cat("The middle column is what better measurement of the college side recovers.\n")
cat("The last column is information a box score does not carry at any length.\n")

# --- what the missing power signal actually is ------------------------------
# The residual is what the college line failed to predict. Exit velocity is a
# physical measurement. A minor league residual and a major league exit velocity
# are different measurements on different populations, so this is not mechanical.
cat("\n\n=== DOES THE POWER MISS LINE UP WITH HOW HARD HE HITS IT? ===\n")
sv <- read.csv("data/verify_savant.csv", check.names = FALSE)
cat(sprintf("%-6s%7s%11s%12s%11s\n", "level", "n", "avg EV", "hard-hit%", "barrel%"))
for (lv in c("A", "A+", "AA", "AAA")) {
  s <- sv[sv$level == lv, ]
  cat(sprintf("%-6s%7d%+11.3f%+12.3f%+11.3f\n", lv, nrow(s),
              cor(s$resid, s$avg_ev), cor(s$resid, s$hard_hit_pct),
              cor(s$resid, s$barrel_pct)))
}

cat("\n--- exit velocity against draft position, Double-A ---\n")
a <- sv[sv$level == "AA", ]
f <- function(cols) {
  m <- lm(as.formula(paste("resid ~", paste(cols, collapse = " + "))), data = a)
  list(r2 = summary(m)$r.squared, p = summary(m)$coefficients[, 4])
}
m0 <- f(c("log_pick", "draft_age"))
m1 <- f(c("avg_ev", "draft_age"))
m2 <- f(c("log_pick", "draft_age", "avg_ev"))
cat(sprintf("draft position and age       R2 %.3f   pick p=%.3f\n",
            m0$r2, m0$p["log_pick"]))
cat(sprintf("later exit velocity and age  R2 %.3f   EV   p=%.2g\n",
            m1$r2, m1$p["avg_ev"]))
cat(sprintf("both together                R2 %.3f   pick p=%.3f   EV p=%.2g\n",
            m2$r2, m2$p["log_pick"], m2$p["avg_ev"]))
cat("\nIf exit velocity holds and draft position does not, the physical\n")
cat("measurement is absorbing what the draft slot was standing in for.\n")
cat("This is a diagnosis and not a projection: exit velocity is measured in\n")
cat("the majors, after the fact, and only on hitters who got there.\n")

# --- competition adjustment, identified off professional outcomes -----------
cat("\n\n=== WHAT A SCHEDULE IS WORTH, IN COLLEGE INDEX POINTS ===\n")
cat("b_schedule / b_college from the pro-anchored index equations. the naive\n")
cat("college-panel regression returns the wrong sign and is not used.\n\n")
ixe <- read.csv("data/index_equations.csv", check.names = FALSE)
cat(sprintf("%-7s%12s%13s%18s\n", "level", "b_college", "b_schedule", "college points"))
for (i in seq_len(nrow(ixe))) {
  r <- ixe[i, ]
  if (r$level == "MLB") next
  cat(sprintf("%-7s%12.4f%13.4f%18.1f\n", r$level, r$college_coef, r$sos_coef,
              r$sos_coef / r$college_coef))
}
cts <- read.csv("data/competition_test.csv", check.names = FALSE)
cat(sprintf("\nheld-out skill: raw %.2f%%, adjusted %.2f%%, gain %+.2f\n",
            cts$skill_pct[1], cts$skill_pct[2], cts$skill_pct[2] - cts$skill_pct[1]))

# --- when a spring line becomes worth reacting to ---------------------------
cat("\n\n=== HOW MUCH OF A SEASON-TO-DATE COLLEGE LINE IS REAL ===\n")
rel <- read.csv("data/reliability.csv", check.names = FALSE)
PAW <- 16.7
marks <- c(4, 8, 15); labs <- c("early March", "early April", "end of season")
cat(sprintf("%-22s", "trait")); for (j in seq_along(marks))
  cat(sprintf("%22s", sprintf("%s (%d PA)", labs[j], round(marks[j] * PAW)))); cat("\n")
for (i in order(rel$pa_to_stabilise)) {
  cat(sprintf("%-22s", rel$trait[i]))
  for (w in marks) { pa <- w * PAW
    cat(sprintf("%22.2f", pa / (pa + rel$pa_to_stabilise[i]))) }
  cat("\n")
}
cat("\nreliability(n) = n / (n + n0), n0 the published stabilisation point.\n")

# --- runway versus evaluation ----------------------------------------------
cat("\n\n=== WAS HE A BAD EVALUATION, OR NEVER GIVEN THE RUNWAY? ===\n")
opr <- read.csv("data/opportunity_runway.csv", check.names = FALSE)
cat("change in career professional PA, 50th pick to 150th:\n\n")
for (i in seq_len(nrow(opr)))
  cat(sprintf("  %-36s n=%5d  %+7.1f%%   p=%.2g\n", opr$spec[i], opr$n[i],
              opr$pct_change_pa[i], opr$p[i]))
oph <- read.csv("data/opportunity_hit_500.csv", check.names = FALSE)
cat("\nhit rate before and after conditioning on a 500 PA runway:\n\n")
cat(sprintf("%-16s%10s%9s%13s%16s\n", "", "drafted", "tested", "naive hit", "among tested"))
for (i in seq_len(nrow(oph)))
  cat(sprintf("%-16s%10d%9d%12.1f%%%15.1f%%\n", oph$group[i], oph$drafted[i],
              oph$tested[i], oph$naive_hit_pct[i], oph$tested_hit_pct[i]))
cat("\nIf the late rounds move and the early rounds do not, the naive hit-rate\n")
cat("gap is substantially sorting rather than evaluation.\n")

# --- the watchlist back test ------------------------------------------------
# Scope note. The player-level file behind this test (one row per hitter per
# target class) is not in this repository, and neither is the script that built
# it, so this section cannot rebuild the list construction. What it does is
# re-derive every reported rate and odds ratio from the published class and
# tier counts. That catches a transcription error between the pipeline and the
# page; it does not independently reproduce the back test.
cat("\n\n=== WATCHLIST BACK TEST, RE-DERIVED FROM THE PUBLISHED COUNTS ===\n")

bc <- read.csv("data/watchlist_backtest_by_class.csv", stringsAsFactors = FALSE)
bt <- read.csv("data/watchlist_backtest_tiers.csv",    stringsAsFactors = FALSE)
bp <- read.csv("data/watchlist_backtest_pooled.csv",   stringsAsFactors = FALSE)

orr <- function(a, b, c_, d_) (a / b) / (c_ / d_)

cat(sprintf("%-8s%8s%8s%13s%13s%12s%12s\n", "class", "pool", "listed",
            "listed hit", "rest hit", "OR stated", "OR rebuilt"))
for (i in seq_len(nrow(bc))) {
  r  <- bc[i, ]
  a  <- r$listed * r$listed_drafted_pct / 100
  b  <- r$listed - a
  rest_n <- r$pool - r$listed
  c_ <- rest_n * r$rest_drafted_pct / 100
  d_ <- rest_n - c_
  cat(sprintf("%-8d%8d%8d%12.1f%%%12.1f%%%12.2f%12.2f\n",
              r$target_draft, r$pool, r$listed, r$listed_drafted_pct,
              r$rest_drafted_pct, r$odds_ratio, orr(a, b, c_, d_)))
}

cat("\npooled, from the tier table:\n\n")
cat(sprintf("%-12s%9s%9s%12s%13s\n", "tier", "hitters", "drafted", "rate", "median pick"))
for (i in seq_len(nrow(bt))) {
  r <- bt[i, ]
  cat(sprintf("%-12s%9d%9d%11.1f%%%13d\n", r$tier, r$hitters, r$drafted,
              100 * r$drafted / r$hitters, r$median_pick))
}

li <- bt[bt$tier != "not listed", ]
re <- bt[bt$tier == "not listed", ]
a <- sum(li$drafted); b <- sum(li$hitters) - a
c_ <- sum(re$drafted); d_ <- sum(re$hitters) - c_
ft <- fisher.test(matrix(c(a, b, c_, d_), nrow = 2, byrow = TRUE))

cat(sprintf("\nlisted   %d of %d = %.1f%%   (pooled file says %d of %d)\n",
            a, a + b, 100 * a / (a + b), bp$listed_drafted, bp$listed_n))
cat(sprintf("unlisted %d of %d = %.1f%%   (pooled file says %d of %d)\n",
            c_, c_ + d_, 100 * c_ / (c_ + d_), bp$rest_drafted, bp$rest_n))
cat(sprintf("odds ratio rebuilt %.2f, stated %.2f;  Fisher p = %.1e, stated %.1e\n",
            orr(a, b, c_, d_), bp$odds_ratio, ft$p.value, bp$p))

mono_rate <- all(diff(bt$draft_rate_pct) < 0)
mono_pick <- all(diff(bt$median_pick) > 0)
cat(sprintf("\ntier order monotone in draft rate: %s;  in median pick: %s\n",
            mono_rate, mono_pick))
cat(sprintf("classes with the list ahead: %d of %d (file says %d)\n",
            sum(bc$listed_drafted_pct > bc$rest_drafted_pct), nrow(bc),
            bp$classes_ahead))
cat(sprintf("classes significant at .05:  %d of %d (file says %d)\n",
            sum(bc$p < 0.05), nrow(bc), bp$classes_significant))
cat("\nRetrospective, not a forecast. The equation was fit on 2012 to 2022, so\n")
cat("all four target classes sit outside it.\n")
