import os

print("Starting Clara automation pipeline...")

print("\nRunning demo pipeline...")

os.system("python3 scripts/transcript_cleaner.py")
os.system("python3 scripts/extract_account_memo.py")
os.system("python3 scripts/generate_agent_spec.py")

print("\nCreating task tracker items...")

os.system("python3 scripts/create_task.py")

print("\nRunning onboarding pipeline...")

os.system("python3 scripts/apply_onboarding_patch.py")
os.system("python3 scripts/generate_agent_spec.py")

print("Generating pipeline summary and difference file...")
os.system("python3 scripts/generate_diff.py")
os.system("python3 scripts/pipeline_summary.py")
os.system("python3 scripts/generate_accounts_index.py")
print("\nPipeline finished successfully.")