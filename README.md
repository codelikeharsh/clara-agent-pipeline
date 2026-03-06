# Clara Answers Automation Pipeline

## Overview

This project implements a zero-cost automation pipeline that converts messy customer call transcripts into structured configuration for a Retell AI voice agent.

The system simulates Clara’s onboarding workflow where operational information discussed in conversations must be transformed into machine-readable configuration for an AI voice assistant.

The pipeline processes two types of calls:

1. Demo Calls → Preliminary Agent Configuration (v1)
2. Onboarding Calls → Updated Agent Configuration (v2) with change history

The focus of this system is automation, safety, and reproducibility — ensuring operational rules extracted from conversations can be safely converted into deployable AI agent configurations.

---

## Quick Start (For Reviewers)

Run the entire pipeline:

python scripts/run_all.py

This automatically performs:

1. Transcript cleaning
2. Account memo extraction
3. Agent configuration generation (v1)
4. Task creation
5. Onboarding update processing
6. Agent configuration updates (v2)
7. Change log generation
8. Diff viewer generation
9. Batch processing summary generation
10. Dashboard data generation

Outputs are written to:

outputs/accounts/

Example:

outputs/accounts/account_001/

---

## Problem Context

Customer onboarding conversations often contain operational information such as:

• business hours  
• supported services  
• emergency definitions  
• call routing rules  
• integration constraints  

However these conversations are unstructured and conversational.

Manually converting them into AI configuration is:

• slow  
• error-prone  
• difficult to audit  

This project demonstrates how automated pipelines can transform messy conversations into structured, version-controlled configuration.

---

## System Architecture

The pipeline converts:

Unstructured Transcripts  
↓  
Transcript Cleaning  
↓  
Information Extraction  
↓  
Account Memo (Structured Data)  
↓  
Agent Specification Generator  
↓  
Versioned Configuration Outputs  

This mirrors how internal automation systems convert human input into structured configuration used by production systems.

---

## Pipeline A — Demo Call → Agent v1

The v1 configuration acts as a preliminary draft generated from the demo conversation before the formal onboarding process.

Input  
Demo call transcript

Processing Flow

Demo Transcript  
↓  
Transcript Cleaner  
↓  
Account Data Extraction  
↓  
Account Memo JSON  
↓  
Agent Prompt Generator  
↓  
Retell Agent Specification (v1)  
↓  
Stored in versioned outputs  

Output

outputs/accounts/<account_id>/v1/

memo.json  
agent_spec.json  
clean_transcript.txt  

The system generates a first draft configuration of the AI voice agent based on information detected in the call.

Missing information is never guessed and is recorded safely instead.

---

## Pipeline B — Onboarding Call → Agent v2

Input  
Onboarding call transcript

Processing Flow

Onboarding Transcript  
↓  
Update Extraction  
↓  
Load Existing Memo (v1)  
↓  
Apply Patch  
↓  
Generate Updated Memo (v2)  
↓  
Regenerate Agent Spec  
↓  
Generate Change Log  

Output

outputs/accounts/<account_id>/v2/

memo.json  
agent_spec.json  

outputs/accounts/<account_id>/changes.md

Each onboarding update produces a clear change history making configuration changes transparent and auditable.

---

## Project Structure

clara-agent-pipeline/

dataset/  
    demo_calls/  
    onboarding_calls/  

schema/  
    account_memo_schema.json  

scripts/  
    transcript_cleaner.py  
    extract_account_memo.py  
    generate_agent_spec.py  
    apply_onboarding_patch.py  
    create_task.py  
    generate_diff.py  
    generate_accounts_index.py  
    pipeline_summary.py  
    run_all.py  

outputs/  
    accounts/  
    tasks/  
    summary.json  
    accounts_index.json  

dashboard.html  

workflows/  
    demo_pipeline.json  
    onboarding_pipeline.json  

README.md  

The structure resembles a small internal automation service rather than a single script.

---

## Key Components

### Transcript Cleaner

Real transcripts often contain:

• greetings  
• filler phrases  
• repeated confirmations  
• transcription artifacts  

The transcript cleaner removes conversational noise while preserving operational information needed for extraction.

Example

Raw transcript

Hey Ben, can you hear me? Yeah perfect.  
So basically we do EV chargers, hot tub hookups, and panel changes.

Cleaned transcript

we do ev chargers, hot tub hookups, panel changes

Cleaning improves the reliability of downstream extraction.

---

## Account Memo JSON

Each transcript is converted into a structured Account Memo which acts as the system’s internal representation of operational configuration.

Fields include

• company name  
• business hours  
• supported services  
• emergency definitions  
• routing rules  
• call transfer rules  
• integration constraints  
• missing or unclear information  

Example

{
  "account_id": "account_001",
  "company_name": "ABC Fire Protection",
  "services_supported": [
    "sprinkler repair",
    "alarm inspection"
  ],
  "emergency_definition": [
    "sprinkler leak"
  ]
}

---

## Safe Data Handling

Operational systems should never infer configuration without confidence.

If information cannot be reliably extracted the system records it under:

questions_or_unknowns

Example

"company_name": null

questions_or_unknowns  
• company_name not clearly mentioned in transcript

This prevents incorrect system configuration from being generated.

---

## Retell Agent Specification

From the structured memo the system generates a Retell AI agent configuration draft.

Example

{
  "agent_name": "ABC Fire Protection Voice Agent",
  "version": "v1",
  "voice_style": "professional"
}

The specification includes

• agent name  
• system prompt  
• business hour variables  
• call transfer rules  
• fallback behavior  

This configuration can serve as the starting point for deploying a production voice assistant.

---

## Versioned Configuration

The system maintains version history for every account configuration.

v1 → generated from demo call  
v2 → generated from onboarding updates  

Each update produces a changelog describing configuration differences.

Example

changes.md

business_hours.start changed from 8 → 7  
business_hours.end changed from 5 → 6  
integration_constraint added  

This makes configuration updates traceable and auditable.

---

## Diff Viewer

The pipeline generates a diff viewer that highlights differences between v1 and v2 configurations.

Example

outputs/accounts/account_001/diff.txt

Example diff

business_hours.start: 8 → 7  
business_hours.end: 5 → 6  

This helps reviewers quickly understand configuration changes between versions.

---

## Task Tracker Simulation

After generating a v1 agent configuration the pipeline automatically creates a task entry representing the onboarding workflow step where the configuration draft would normally be reviewed.

These task items are stored locally:

outputs/tasks/

Example task file

account_001_task.json

This simulates integration with task tools such as Asana, Jira, or Linear while respecting the assignment’s zero-cost constraint.

---

## Batch Processing and Metrics

The pipeline supports batch processing of transcripts and produces a summary report.

outputs/summary.json

Example

{
  "accounts_processed": 4,
  "v1_configs_generated": 4,
  "v2_updates_generated": 4
}

This provides quick visibility into pipeline execution.

---

## Dashboard

A simple dashboard is included to visualize pipeline outputs.

dashboard.html

The dashboard displays:

• number of processed accounts  
• v1 and v2 configurations  
• generated files  
• account status  

Open the dashboard locally:

open dashboard.html

This provides a simple UI for inspecting pipeline outputs.

---

## Zero Cost Design

The assignment specifies a zero-cost constraint.

This implementation uses only:

• Python scripts  
• local JSON storage  
• rule based extraction  

No external APIs or paid services are required.

---

## Known Limitations

• extraction currently uses rule based heuristics  
• audio transcription is not implemented  
• routing rule extraction is simplified  

These limitations reflect the assignment constraint of zero external services.

---

## Potential Production Improvements

In a production environment the system could be extended with

• automatic speech transcription  
• LLM based information extraction  
• direct Retell API integration  
• CRM integration for scheduling and dispatch  
• dashboard UI for account management  
• automated schema validation  
• visual configuration diff tools  

---

## Testing the Pipeline

The repository includes multiple demo and onboarding transcripts to validate system behavior.

Test scenarios include:

• transcripts with clearly stated company names  
• transcripts missing company information  
• transcripts containing multiple services  
• onboarding updates modifying business hours  
• onboarding updates introducing integration constraints  

This ensures the pipeline handles both complete and incomplete operational data safely.

---

## Reviewer Note

This project intentionally prioritizes safe configuration extraction over aggressive inference.

If a field cannot be confidently extracted from the transcript the system records it under questions_or_unknowns instead of guessing values.

This prevents incorrect operational configuration from being generated.

---

## Demonstration

A Loom video accompanies this submission demonstrating:

1. Running the pipeline  
2. Generating Agent v1 from a demo call  
3. Applying onboarding updates  
4. Producing Agent v2 and configuration changelog  

---

## Summary

This project demonstrates

• automated extraction of structured data from messy conversations  
• generation of AI agent configuration from operational transcripts  
• safe handling of incomplete information  
• version controlled configuration updates  
• reproducible automation pipelines  

The system is intentionally designed to behave like a small internal automation product rather than a one-off script.