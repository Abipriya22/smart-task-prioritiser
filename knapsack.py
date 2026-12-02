"""
Smart Task Prioritiser - scheduling engine

Idea:
1. Every task gets a priority value (importance x urgency).
2. Big tasks are split into sessions of at most 2 hours.
3. For each day, a 0/1 knapsack picks the sessions that give the
   maximum total value within that day's free hours.
4. A feasibility check (earliest deadline first) warns about deadlines
   that are impossible to meet.
"""

import math
from datetime import date, timedelta


# ---------------------------------------------------------------
# 1. Core algorithm: 0/1 knapsack (dynamic programming)
# ---------------------------------------------------------------
def knapsack(items, capacity):
    """
    items    : list of (units, value) pairs
    capacity : total units available
    returns  : (best_total_value, list of chosen item positions)
    """
    n = len(items)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        units, value = items[i - 1]
        for w in range(capacity + 1):
            if units > w:
                dp[i][w] = dp[i - 1][w]                      # cannot fit: skip
            else:
                take = dp[i - 1][w - units] + value          # take it
                dp[i][w] = max(dp[i - 1][w], take)           # keep the better

    # Backtrack to find which items were chosen
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= items[i - 1][0]

    chosen.reverse()
    return dp[n][capacity], chosen


# ---------------------------------------------------------------
# 2. Priority value = importance x urgency
# ---------------------------------------------------------------
def priority_value(importance, deadline, today):
    days_left = max((deadline - today).days, 1)    # never less than 1 day
    urgency = 10 / days_left
    return importance * urgency


# ---------------------------------------------------------------
# 3. Split big tasks into sessions
# ---------------------------------------------------------------
def split_tasks(tasks, max_session_hours=2):
    sessions = []
    for t in tasks:
        total = t["hours"]
        parts = math.ceil(total / max_session_hours)
        left = total
        for p in range(1, parts + 1):
            h = min(max_session_hours, left)
            left -= h
            title = t["title"] if parts == 1 else f'{t["title"]} ({p}/{parts})'
            sessions.append({
                "title": title,
                "hours": h,
                "total_hours": total,
                "importance": t["importance"],
                "deadline": t["deadline"],
            })
    return sessions


# ---------------------------------------------------------------
# 4. Plan one day
# ---------------------------------------------------------------
def plan_day(tasks, free_hours, today):
    items = []
    for t in tasks:
        units = int(t["hours"] * 2)                       # 30-minute units
        share = t["hours"] / t["total_hours"]             # session's share of the task
        value = priority_value(t["importance"], t["deadline"], today) * share
        items.append((units, value))

    total, chosen = knapsack(items, int(free_hours * 2))
    return total, [tasks[i]["title"] for i in chosen]


# ---------------------------------------------------------------
# 5. Plan many days
# ---------------------------------------------------------------
def plan_days(tasks, availability, start):
    """
    availability : list of free hours, one number per day
    returns      : (plan dict {date: [titles]}, list of unscheduled titles)
    """
    remaining = split_tasks(tasks)
    plan = {}

    for offset, free_hours in enumerate(availability):
        day = start + timedelta(days=offset)
        candidates = [t for t in remaining if t["deadline"] >= day]

        if not candidates:
            plan[day] = []
            continue

        _, chosen = plan_day(candidates, free_hours, day)
        plan[day] = chosen
        remaining = [t for t in remaining if t["title"] not in chosen]

    at_risk = [t["title"] for t in remaining]
    return plan, at_risk


# ---------------------------------------------------------------
# 6. Feasibility check (earliest deadline first)
# ---------------------------------------------------------------
def feasibility_check(tasks, availability, start):
    """Returns a list of (task title, hours short) for impossible deadlines."""
    last_day = start + timedelta(days=len(availability) - 1)

    def hours_until(deadline):
        end = min(deadline, last_day)
        days = (end - start).days + 1
        return sum(availability[:max(days, 0)])

    warnings = []
    needed = 0
    for t in sorted(tasks, key=lambda t: t["deadline"]):
        available = hours_until(t["deadline"])
        if needed + t["hours"] > available:
            warnings.append((t["title"], needed + t["hours"] - available))
        else:
            needed += t["hours"]
    return warnings


# ---------------------------------------------------------------
# Demo (runs only when you run this file directly)
# ---------------------------------------------------------------
if __name__ == "__main__":
    # Test 1: the worked example from the plan (expect (15, [0, 3]))
    print("Knapsack example:", knapsack([(2, 8), (3, 9), (1, 5), (2, 7)], 4))
    print()

    today = date(2026, 12, 2)
    tasks = [
        {"title": "Aptitude mock test", "hours": 2,   "importance": 9, "deadline": date(2026, 12, 4)},
        {"title": "Project README",     "hours": 1.5, "importance": 6, "deadline": date(2026, 12, 7)},
        {"title": "Tidy notes",         "hours": 1,   "importance": 3, "deadline": date(2026, 12, 12)},
        {"title": "Coding practice",    "hours": 2,   "importance": 8, "deadline": date(2026, 12, 6)},
        # Uncomment to test a big task and the warnings:
        # {"title": "Big assignment",   "hours": 10,  "importance": 9, "deadline": date(2026, 12, 7)},
    ]
    availability = [2, 2, 2, 2, 2, 2]   # free hours for Dec 2 to Dec 7

    # One-day plan
    total, chosen = plan_day(split_tasks(tasks), 4, today)
    print("Plan for 4 free hours today:", round(total, 1), chosen)
    print()

    # Multi-day plan
    plan, at_risk = plan_days(tasks, availability, today)
    print("Day-wise plan:")
    for day, titles in plan.items():
        print(" ", day, titles)
    print("Not scheduled in this window:", at_risk)
    print()

    # Warnings
    warnings = feasibility_check(tasks, availability, today)
    if warnings:
        for title, short in warnings:
            print(f"WARNING: '{title}' is {short} hours short of its deadline")
    else:
        print("No deadline warnings.")