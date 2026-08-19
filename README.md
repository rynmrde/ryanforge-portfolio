# RyanForge portfolio demonstrations

**Python & API Automation Developer | Back-End Scripts, Data Workflows, and QA**

This repository contains three independent technical demonstrations. They are not client projects and make no claim about prior paid work, client outcomes, endorsements, certifications, or years of experience.

Each example is local, reproducible, and tested with included fixtures.

## 1. API health-status classifier

`api_health_check/worker_health_check.py` classifies sample HTTP and transport outcomes into bounded states and writes JSON and CSV reports. It accepts a non-sensitive worker label and does not make network requests or handle credentials.

The included test covered five scenarios: a successful response, timeout, authentication error, rate limit, and server error. The observed classifications were `ready`, `temporary_failure`, `authentication_related`, `cooldown`, and `temporary_failure`.

```bash
cd api_health_check
python3 worker_health_check.py --scenario success --output-dir output
```

## 2. CSV data-validation utility

`data_validation/validate_contacts.py` validates local CSV data against required `id`, `email`, and `country` columns. It writes a JSON validation report and a cleaned CSV containing only valid rows.

The included four-row fixture produced two valid rows and two documented validation issues: one invalid email address and one missing email value.

```bash
cd data_validation
python3 validate_contacts.py sample_contacts.csv --output-dir output
```

## 3. Release-readiness QA checker

`release_qa/release_readiness.py` checks local manifest metadata, required file presence, and simple secret-marker patterns. It writes a JSON report that identifies each check and its result.

The included fixture passed seven checks covering required metadata, required files, and the absence of the demo's secret-marker patterns.

```bash
cd release_qa
python3 release_readiness.py manifest.json --output output/release_readiness_report.json
```

## Working approach

For clearly scoped work, RyanForge confirms the required inputs and acceptance criteria, builds the smallest maintainable solution, validates observable results, and supplies concise hand-off instructions. Relevant work includes Python utilities, API integrations, data cleanup and validation, debugging, targeted tests, QA, and technical documentation.

RyanForge takes on work only when the inputs, access, timeline, and success criteria are concrete enough to support a professional delivery.

## Reproducing the demonstrations

Run the commands in each section with Python 3. The demonstrations use only the Python standard library and the included local fixtures.
