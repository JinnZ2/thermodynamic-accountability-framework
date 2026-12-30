#!/usr/bin/env python3
"""
care_ledger.py

Care inside a household, entered in hours, joules and money.
Three model households, average US diary days. No real family is in here.

    python3 care_ledger.py             print every number used in README.md
    python3 care_ledger.py --selftest  run the gates, exit 1 if one fails

OBSERVED = read at the numbered source in README.md
DERIVED  = arithmetic on those
PROPOSED = a construction, marked where it is used
VOID     = no measurement found, never zero

Joules are metabolic (food energy the body burns) ABOVE REST, not
mechanical work. stdlib only. CC0.
"""

import sys

KJ_PER_KCAL = 4.184
KG_PER_LB = 0.45359237


def rest_kj_per_h(lb, inches, age, male):
    """Resting burn, Mifflin-St Jeor equation [2]."""
    kg, cm = lb * KG_PER_LB, inches * 2.54
    kcal_day = 10 * kg + 6.25 * cm - 5 * age + (5 if male else -161)
    return kcal_day * KJ_PER_KCAL / 24


# ---------------------------------------------------------------- INPUT
# Bodies: mean US adult 20+ [1]. Age 35 is ASSUMED.
REST = {"mother": rest_kj_per_h(171.8, 63.5, 35, False),
        "father": rest_kj_per_h(199.0, 68.9, 35, True)}

# line: (MET low, mid, high [3], hired wage $/h, US median May 2025 [4])
LINES = {
    "cleaning, laundry": (2.3, 2.8, 3.3, 17.07),
    "cooking": (2.0, 2.3, 3.5, 17.98),
    "yard": (2.3, 3.8, 5.0, 18.82),
    "other household": (1.3, 2.5, 3.3, 17.07),
    "shopping": (2.3, 2.3, 3.3, 17.07),
    "body care of child": (2.0, 2.5, 3.5, 16.82),
    "play": (2.3, 2.8, 3.5, 16.82),
    "teaching, reading": (1.3, 1.3, 1.5, 16.82),
    "other child care": (1.3, 2.0, 2.5, 16.82),
    "driving for child": (1.3, 2.0, 2.5, 17.93),
}
WAGE_ALL_JOBS, WAGE_CHILDCARE, WAGE_AIDE = 24.51, 16.82, 17.21      # [4]
AGENCY = 35.00                 # home care agency, $/h, 2025 median [5]
KWH = 0.18                     # electricity, $/kWh, US 2026 [6]
JOB_MET = {"desk": 1.5, "standing, light": 1.8, "lifting": 3.3}     # [3]

# Diaries 2015-19, married parents, youngest child under 6, h/day over
# all seven days [7]. Order follows LINES, then paid work.
HOME = {
    "mother": (1.49, 1.68, .08, .28, .63, 1.43, .98, .36, .73, .30, .05),
    "father": (.18, .29, .15, .34, .33, .36, .52, .09, .20, .08, 6.21)}
BOTH_WORK = {
    "mother": (.65, .81, .04, .24, .44, 1.21, .65, .17, .41, .33, 4.82),
    "father": (.28, .46, .19, .49, .30, .60, .57, .13, .26, .19, 5.92)}
SLEEP_WASH = 9.57              # her sleep and grooming, h/day [7]
AWAKE_WATCH = 3.69             # her watching while doing something else, on
#                                no line above; adults with a child <6, 2025 [8]

# An elder in the home
ELDER_GIVES = 50 / 60          # h/day less housework for the mother [9]
ELDER_NEEDS = (77.4 * 12 / 365, 29.2 / 7)          # h/day, low [10], high [11]
MEMORY = (151 * 12 / 365, 283 * 12 / 365)          # start, 8 years on [12]
SWING = {"mild": (16.4, 60.5, 45.7), "severe": (84.4, 102.5, 186.9)}
#        h/month: body care, help in the household, watching [13]

# One mother, no partner: diaries 2003-07, youngest child 1 to 12 [14].
# care, housework, shopping, errands, paid work
ONE = {"one mother": (95 / 60, 119 / 60, 28 / 60, 8 / 60, 202 / 60),
       "partnered mother": (109 / 60, 164 / 60, 35 / 60, 6 / 60, 171 / 60),
       "partnered father": (56 / 60, 80 / 60, 19 / 60, 4 / 60, 340 / 60)}
ONE_WAGE = (16.82, 17.07, 17.07, 17.07)
ONE_REST_OF_DAY = 530 / 60 + 50 / 60 + 52 / 60 + 78 / 60
#        her sleep, washing, meals, travel [14]
WITH_CHILD = {"one mother": (411 / 60, 590 / 60),
              "partnered mother": (347 / 60, 329 / 60)}
#        child there, no partner there: weekday, weekend day [14]
WEEK_PAY = {"women": 1089, "men": 1326}            # full time, 2025 [15]

# Child with special needs, hours ON TOP of an ordinary child's
EXTRA_DIARY = 2.49             # autism, son or daughter 17 to 53 [16]
EXTRA_ASKED = (3.6, 2.0, 6.5)  # hands-on, household, watching, 1992 [17]

# Price test: job, MET of one matching task [3], median wage [4].
# Picked by hand, not a sample. One body for all rows, so that only the
# way of counting energy changes between the two columns.
PRICE_TEST = (("receptionist", "desk", 1.5, 18.27),
              ("medical secretary", "desk", 1.5, 22.08),
              ("executive secretary", "desk", 1.5, 36.82),
              ("lawyer", "desk", 1.5, 76.76),
              ("child care worker", "hands", 2.0, 16.82),
              ("home care aide", "hands", 3.0, 17.21),
              ("nursing assistant", "hands", 3.0, 20.32),
              ("construction laborer", "hands", 4.0, 22.66),
              ("carpenter", "hands", 4.3, 29.12))

NIGHT_KJ = 673                 # awake half sitting minus asleep, 8 h [18]


# ---------------------------------------------------------------- MODEL
def mj(who, hours, level=1):
    """Joules above rest for the home lines, MJ/day."""
    return sum(h * (m[level] - 1) * REST[who]
               for h, m in zip(hours, LINES.values())) / 1000


def hired(hours):
    """What the home lines cost at hired wages, $/day."""
    return sum(h * m[3] for h, m in zip(hours, LINES.values()))


def low_side(gap, unit):
    """Which side a ruler values lower, by half the gap.
    A fact about the ruler. Nobody owes it."""
    return "%s side %s low" % ("his" if gap > 0 else "her",
                               unit % abs(gap / 2))


def rulers(day):
    m, f = day["mother"], day["father"]
    out = {
        "home work at a hired wage": (hired(m) - hired(f), "$%.2f"),
        "the same, paychecks shared": (
            hired(m) - hired(f) + (m[-1] - f[-1]) * WAGE_ALL_JOBS, "$%.2f"),
        "hours, home and job": (sum(m) - sum(f), "%.2f h")}
    for job in ("desk", "lifting"):
        j = {w: mj(w, day[w]) + day[w][-1] * (JOB_MET[job] - 1)
             * REST[w] / 1000 for w in day}
        out["joules, jobs at " + job] = (j["mother"] - j["father"], "%.2f MJ")
    return out


def left_behind():
    """Two parents' hours minus hers. Low end: his third of the chores
    leaves with him (PROPOSED). Child care is not cut: the children stay."""
    one, a, b = ONE.values()
    low, high = [], []
    for i in range(4):
        both = a[i] + b[i]
        high.append(both - one[i])
        low.append(high[0] if i == 0 else max(0, both * 2 / 3 - one[i]))
    return low, high


def child_benefit(wages_month):
    """US disability benefit for a child, one parent, one child, wages
    only, federal part, 2026 [19][20]. $/month."""
    counted = max(0, (wages_month - 85) / 2 - 994 - 20)
    return max(0, 994 - counted)


def per_mj(wage, met, count, who="mother"):
    """$ for one megajoule. count: "above" rest, or "whole" body burn."""
    return wage / ((met - (count == "above")) * REST[who] / 1000)


def spread(rows, count):
    p = [per_mj(w, met, count) for _, _, met, w in rows]
    return max(p) / min(p)


def cover_ratio(price_hour, pay_hour, kept=1.0):
    """Hours of job that pay for one bought hour of care. kept = share of
    an earned dollar that stays. A static break-even, not a loop."""
    return price_hour / (pay_hour * kept)


def break_even(pay_hour, tax=0.0, leave=0.0, future=0.0):
    """Highest price at which one bought hour pays for itself, $/h.
    tax = share of the next dollar lost, leave = paid leave she would get
    by staying home, future = later pay kept by working. From the first
    outside review."""
    return pay_hour * (1 - tax) - leave + future


def loop_gain(price_hour, pay_hour, spent=1.0, dropped=1.0, kept=1.0):
    """More care on her -> job hours drop (dropped, h per h) -> pay drops
    -> less bought care (spent, share of the lost pay that had bought
    care) -> more care on her. Below 1 it settles, at 1 or more it runs.
    Linear, PROPOSED. spent and dropped: VOID, 1.0 is their ceiling."""
    return spent * dropped * kept * pay_hour / price_hour


# ---------------------------------------------------------------- PRINT
def household_1():
    print("1  MOTHER AT HOME, FATHER FULL TIME, CHILD UNDER 6")
    print("   rest: mother %.0f W, father %.0f W" % tuple(
        REST[w] / 3.6 for w in REST))
    for i, name in enumerate(LINES):
        a, b = HOME["mother"][i], HOME["father"][i]
        print("   %-20s %5.2f h %5.2f h" % (name, a, b))
    for w, h in HOME.items():
        print("   %s: home work %.2f h, %.2f MJ (%.2f to %.2f), $%.2f; "
              "job %.2f h, $%.2f" % (
                  w, sum(h[:-1]), mj(w, h), mj(w, h, 0), mj(w, h, 2),
                  hired(h), h[-1], h[-1] * WAGE_ALL_JOBS))
    for name, (gap, unit) in rulers(HOME).items():
        print("   ruler: %-28s %s" % (name, low_side(gap, unit)))
    for name, d in (("mother at home", HOME), ("both full time", BOTH_WORK)):
        bill = hired(d["mother"]) + hired(d["father"])
        pay = (d["mother"][-1] + d["father"][-1]) * WAGE_ALL_JOBS
        print("   %s: bill $%.0f, pay $%.0f, bill/pay %.0f%%" % (
            name, bill, pay, 100 * bill / pay))


def joules_as_price():
    print("\n2  JOULES AS A PRICE, counted two ways")
    m = mj("mother", HOME["mother"])
    whole = m + sum(HOME["mother"][:-1]) * REST["mother"] / 1000
    print("   her home work: %.2f MJ above rest = $%.2f of electricity, "
          "%.2f MJ whole body = $%.2f" % (
              m, m / 3.6 * KWH, whole, whole / 3.6 * KWH))
    print("   %-22s %4s %7s   above rest   whole body, $/MJ" % (
        "job", "MET", "$/h"))
    for name, _, met, wage in PRICE_TEST:
        print("   %-22s %4.1f %7.2f %10.2f %12.2f" % (
            name, met, wage, per_mj(wage, met, "above"),
            per_mj(wage, met, "whole")))
    hands = [x for x in PRICE_TEST if x[1] == "hands"]
    desk = [x for x in PRICE_TEST if x[1] == "desk"]
    for name, rows in (("hands-on jobs", hands), ("desk jobs", desk),
                       ("all nine", PRICE_TEST)):
        print("   spread, %-14s %5.2fx above rest, %5.2fx whole body, "
              "%5.2fx by the hour" % (
                  name, spread(rows, "above"), spread(rows, "whole"),
                  max(x[3] for x in rows) / min(x[3] for x in rows)))
    aide = per_mj(17.21, 3.0, "whole")
    print("   whole body, desk against a home care aide: %.1f to %.1f times "
          "the pay per MJ" % (min(per_mj(w, m, "whole") for _, _, m, w in desk)
                              / aide, max(per_mj(w, m, "whole")
                                          for _, _, m, w in desk) / aide))
    light = per_mj(17.21, 1.8, "whole")
    print("   if the aide's task is the light one, 1.8 MET: $%.2f a "
          "megajoule, desk %.1f to %.1f times that, hands-on spread %.2fx" % (
              light, per_mj(18.27, 1.5, "whole") / light,
              per_mj(76.76, 1.5, "whole") / light,
              light / min(per_mj(w, m, "whole") for _, _, m, w in hands)))
    print("   electricity            $%.2f for a megajoule" % (KWH / 3.6))
    print("   night watch, awake 8 h: %d kJ more than asleep = $%.3f; "
          "at a child care wage $%.2f" % (
              NIGHT_KJ, NIGHT_KJ / 3600 * KWH, 8 * WAGE_CHILDCARE))


def household_2():
    print("\n3  AN ELDER IN THE HOME")
    own = sum(HOME["mother"])
    room = 24 - SLEEP_WASH - own
    base = rulers(HOME)["the same, paychecks shared"][0]
    print("   her day before: %.2f h of work, %.2f h left for meals, rest "
          "and all else" % (own, room))
    bill = hired(HOME["mother"]) + hired(HOME["father"])
    pay = (HOME["mother"][-1] + HOME["father"][-1]) * WAGE_ALL_JOBS
    off = ELDER_GIVES * 17.07
    print("   first: the elder gives %.2f h; %s; bill/pay %.0f%%" % (
        ELDER_GIVES, low_side(base - off, "$%.2f"),
        100 * (bill - off) / pay))
    print("          before it was  %s" % low_side(base, "$%.2f"))
    for name, h in (("needs care, low", ELDER_NEEDS[0]),
                    ("needs care, high", ELDER_NEEDS[1]),
                    ("memory going, start", MEMORY[0]),
                    ("memory going, 8 years on", MEMORY[1])):
        print("   %-25s %.2f h on her: %s; left in her day %+.2f h; "
              "bill/pay %.0f%%" % (
                  name, h, low_side(base + h * WAGE_AIDE, "$%.2f"), room - h,
                  100 * (bill + h * WAGE_AIDE) / pay))
    print("   hours into the elder for each hour the elder gave: "
          "%.1f to %.1f" % tuple(h / ELDER_GIVES for h in ELDER_NEEDS))
    good, bad = (sum(SWING[k]) * 12 / 365 for k in SWING)
    mean = (good + bad) / 2
    print("   good day %.1f h, bad day %.1f h, average %.1f h; sized to the "
          "bad day $%.0f, to the average $%.0f" % (
              good, bad, mean, bad * WAGE_AIDE, mean * WAGE_AIDE))
    print("   watching, share of severe care: %.0f%%" % (
        100 * SWING["severe"][2] / sum(SWING["severe"])))


def household_3():
    print("\n4  ONE MOTHER, NO SECOND ADULT")
    for k, v in ONE.items():
        print("   %-17s home work %.2f h, job %.2f h, together %.2f h" % (
            k, sum(v[:4]), v[4], sum(v)))
    for k, (wd, we) in WITH_CHILD.items():
        print("   %-17s with a child, no partner there: %.2f h/day" % (
            k, (5 * wd + 2 * we) / 7))
    low, high = left_behind()
    price = [sum(h * w for h, w in zip(x, ONE_WAGE)) for x in (low, high)]
    print("   hours short of two parents: %.2f to %.2f h/day, "
          "$%.0f to $%.0f" % (
        sum(low), sum(high), *price))
    one = ONE["one mother"]
    pay, home = one[4] * WAGE_ALL_JOBS, sum(
        h * w for h, w in zip(one, ONE_WAGE))
    print("   pay $%.0f, home work at hired wages $%.0f = %.0f%%" % (
        pay, home, 100 * home / pay))
    room = 24 - ONE_REST_OF_DAY - sum(one)
    print("   left in her day: %.2f h, all her rest included" % room)
    hands = sum(EXTRA_ASKED[:2])
    for name, h in (("autism, diaries", EXTRA_DIARY),
                    ("hands-on, asked", hands),
                    ("with the watching, asked", sum(EXTRA_ASKED))):
        print("   + child with special needs, %-25s %5.2f h: %+.2f h left; "
              "bill/pay %.0f%%" % (
                  name, h, room - h, 100 * (home + h * WAGE_AIDE) / pay))
    w, m = WEEK_PAY["women"], WEEK_PAY["men"]
    print("   one unpaid day: %.0f%% of a two-earner week, 20%% of hers" % (
        100 * w / 5 / (w + m)))
    print("   24 h of cover at a child care wage: $%.0f = %.1f workdays of "
          "median pay" % (24 * WAGE_CHILDCARE, 24 * WAGE_CHILDCARE / (w / 5)))


def loop():
    print("\n5  BREAK-EVEN: hours of job that pay for one hour of care")
    hour = WEEK_PAY["women"] / 40
    for name, pay in (("all-jobs median, $%.2f" % WAGE_ALL_JOBS,
                       WAGE_ALL_JOBS),
                      ("women full time, $%.2f" % hour, hour)):
        for kind, price in (("aide's wage", WAGE_AIDE), ("agency", AGENCY)):
            print("   %-26s %-12s %.2f, and %.2f while the child's benefit "
                  "falls 50 cents a dollar" % (
                      name, kind, cover_ratio(price, pay),
                      cover_ratio(price, pay, .5)))
    print("   the benefit falls from $%d of wages a month and is gone at "
          "$%d" % (2 * 1014 + 85, 2 * (994 + 1014) + 85))


    print("   tax share at which an aide's hour stops paying for itself: "
          "%.0f%%" % (100 * (1 - WAGE_AIDE / WAGE_ALL_JOBS)))
    print("   later pay an hour of job must keep for the agency price to "
          "pay: $%.2f untaxed, $%.2f at 20%% tax" % (
              AGENCY - break_even(WAGE_ALL_JOBS),
              AGENCY - break_even(WAGE_ALL_JOBS, tax=.2)))
    print("\n   THE LOOP, ceiling of its gain (runs at 1 or more)")
    for kind, price in (("aide's wage", WAGE_AIDE), ("agency", AGENCY)):
        print("   %-12s %.2f, and %.2f while the child's benefit falls" % (
            kind, loop_gain(price, WAGE_ALL_JOBS),
            loop_gain(price, WAGE_ALL_JOBS, kept=.5)))


def repo_check():
    print("\n6  AGAINST audit_gdp() IN metrology_audit_thermodynamic.py")
    for name, d in (("mother at home", HOME), ("both full time", BOTH_WORK)):
        h = d["mother"]
        home = 7 * sum(h[:-1])
        print("   %s: job %.0f h/week, home work %.0f, with awake watch "
              "%.0f (the demo: 45 and 85)" % (
                  name, 7 * h[-1], home, home + 7 * AWAKE_WATCH))


def selftest():
    r = {k: v[0] for k, v in rulers(HOME).items()}
    low, high = left_behind()
    gates = {
        "the low side flips between rulers": min(r.values()) < 0 < max(
            r.values()),
        "it flips inside joules alone, by job": (
            r["joules, jobs at desk"] > 0 > r["joules, jobs at lifting"]),
        "one paycheck is under the hired bill": (
            hired(HOME["mother"]) + hired(HOME["father"])
            > (HOME["mother"][-1] + HOME["father"][-1]) * WAGE_ALL_JOBS),
        "two paychecks are over it": (
            hired(BOTH_WORK["mother"]) + hired(BOTH_WORK["father"])
            < (BOTH_WORK["mother"][-1] + BOTH_WORK["father"][-1])
            * WAGE_ALL_JOBS),
        "a lone mother's total is NOT longer": (
            sum(ONE["one mother"]) < sum(ONE["partnered mother"])),
        "her home is short of hours at both ends": 0 < sum(low) < sum(high),
        "care 8 years into dementia overruns her day": (
            24 - SLEEP_WASH - sum(HOME["mother"]) < MEMORY[1]),
        "benefit matches the published 2026 break points": (
            child_benefit(2113) == 994 and child_benefit(4101) == 0
            and child_benefit(2115) < 994),
        "before tax, break-even sits between aide and agency": (
            cover_ratio(WAGE_AIDE, WAGE_ALL_JOBS) < 1
            < cover_ratio(AGENCY, WAGE_ALL_JOBS)),
        "at 30% tax the aide's hour no longer pays": (
            break_even(WAGE_ALL_JOBS, tax=.3) < WAGE_AIDE),
        "the loop's ceiling is LOWER at the dearer price": (
            loop_gain(AGENCY, WAGE_ALL_JOBS) < 1
            < loop_gain(WAGE_AIDE, WAGE_ALL_JOBS)),
        "whole-body joules fit hands-on jobs no worse than hours": (
            spread(PRICE_TEST[4:], "whole")
            <= max(x[3] for x in PRICE_TEST[4:])
            / min(x[3] for x in PRICE_TEST[4:])),
        "counting the resting body shrinks the spread": (
            spread(PRICE_TEST, "whole") < spread(PRICE_TEST, "above")),
        "same energy, unequal pay, on either count": (
            abs(spread(PRICE_TEST[:4], "whole")
                - spread(PRICE_TEST[:4], "above")) < 1e-9
            and spread(PRICE_TEST[:4], "whole") > 2),
        "a desk hour beats an aide's hour per MJ on both counts": all(
            per_mj(18.27, 1.5, c) > per_mj(17.21, m, c)
            for c in ("above", "whole") for m in (1.8, 3.0)),
    }
    for name, ok in gates.items():
        print("%-4s %s" % ("ok" if ok else "FAIL", name))
    return all(gates.values())


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    household_1()
    joules_as_price()
    household_2()
    household_3()
    loop()
    repo_check()
