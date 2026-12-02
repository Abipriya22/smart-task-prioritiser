from datetime import date, timedelta
import math

def knapsack(tasks,capacity):
    n=len(tasks)
    dp=[[0]*(capacity+1) for _ in range(n+1)]

    for i in range(1,n+1):
        hours,value=tasks[i-1]
        for w in range(capacity+1):
            if hours>w:
                dp[i][w]=dp[i-1][w]
            else:
                take=dp[i-1][w-hours]+value
                dp[i][w]=max(dp[i-1][w],take)

    chosen=[]
    for i in range(n,0,-1):
        if dp[i][w]!=dp[i-1][w]:
            chosen.append(i-1)
            w=w-tasks[i-1][0]

    chosen.reverse()
    return dp[n][capacity],chosen

def priority_value(importance, deadline, today):
    days_left = max((deadline - today).days, 1)   # never less than 1 day
    urgency = 10 / days_left
    return importance * urgency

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


def plan_day(tasks, free_hours, today):
    items = []
    for t in tasks:
        units = int(t["hours"] * 2)
        share = t["hours"] / t["total_hours"]
        value = priority_value(t["importance"], t["deadline"], today) * share
        items.append((units, value))

    total, chosen = knapsack(items, int(free_hours * 2))
    return total, [tasks[i]["title"] for i in chosen]


def plan_days(tasks, availability, start):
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

today = date(2026, 12, 2)
tasks = [
    {"title": "Aptitude mock test", "hours": 2,   "importance": 9, "deadline": date(2026, 12, 4)},
    {"title": "Paper work",     "hours": 1.5, "importance": 6, "deadline": date(2026, 12, 7)},
    {"title": "PPT submission",         "hours": 1,   "importance": 3, "deadline": date(2026, 12, 12)},
    {"title": "Poster submission",    "hours": 2,   "importance": 8, "deadline": date(2026, 12, 6)},
    {"title": "Big assignment", "hours": 10, "importance": 9, "deadline": date(2026, 12, 3)},
]

plan, at_risk = plan_days(tasks, [2, 2, 2, 2, 2, 2], today)
for day, titles in plan.items():
    print(day, titles)
print("At risk:", at_risk)