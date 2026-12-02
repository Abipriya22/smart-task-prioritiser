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

tasks = [(2, 8), (3, 9), (1, 5), (2, 7)]
print(knapsack(tasks, 4))