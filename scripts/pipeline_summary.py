import os
import json

ACCOUNTS_PATH = "outputs/accounts"
SUMMARY_PATH = "outputs/summary.json"

def generate_summary():

    accounts = os.listdir(ACCOUNTS_PATH)

    total_accounts = 0
    v1_count = 0
    v2_count = 0

    for account in accounts:

        account_path = f"{ACCOUNTS_PATH}/{account}"

        if not os.path.isdir(account_path):
            continue

        total_accounts += 1

        if os.path.exists(f"{account_path}/v1"):
            v1_count += 1

        if os.path.exists(f"{account_path}/v2"):
            v2_count += 1

    summary = {
        "accounts_processed": total_accounts,
        "v1_configs_generated": v1_count,
        "v2_updates_generated": v2_count
    }

    with open(SUMMARY_PATH, "w") as f:
        json.dump(summary, f, indent=2)

    print("Pipeline summary written to outputs/summary.json")


if __name__ == "__main__":
    generate_summary()