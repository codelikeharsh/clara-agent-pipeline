import json
import os

ACCOUNTS_PATH = "outputs/accounts"
TASK_PATH = "outputs/tasks"

os.makedirs(TASK_PATH, exist_ok=True)

accounts = os.listdir(ACCOUNTS_PATH)

for account in accounts:

    memo_path = f"{ACCOUNTS_PATH}/{account}/v1/memo.json"

    if not os.path.exists(memo_path):
        continue

    with open(memo_path) as f:
        memo = json.load(f)

    task = {
        "account_id": memo["account_id"],
        "company_name": memo["company_name"],
        "status": "agent_draft_generated",
        "notes": "Demo call processed. Agent v1 created."
    }

    with open(f"{TASK_PATH}/{account}_task.json", "w") as f:
        json.dump(task, f, indent=2)

    print(f"Created task for {account}")