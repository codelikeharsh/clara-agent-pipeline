import os
import json

ACCOUNTS_PATH = "outputs/accounts"

def run():

    accounts = []

    for account in os.listdir(ACCOUNTS_PATH):

        path = f"{ACCOUNTS_PATH}/{account}"

        if not os.path.isdir(path):
            continue

        files = []

        for root, dirs, fs in os.walk(path):
            for f in fs:
                files.append(f)

        accounts.append({
            "account_id": account,
            "has_v2": os.path.exists(f"{path}/v2"),
            "files": files
        })

    with open("outputs/accounts_index.json","w") as f:
        json.dump(accounts,f,indent=2)

    print("Accounts index generated")

if __name__ == "__main__":
    run()