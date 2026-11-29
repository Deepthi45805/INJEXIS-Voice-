# Devfolio submission summary

## Project
INJEXIS Voice — a voice-first invoice security assistant for small businesses.

## Problem
Small-business users may struggle to inspect invoice attachments for suspicious instructions, unfamiliar vendor identities, and risky payment wording.

## Solution
A voice-led workflow that extracts invoice text in a restricted parser service, runs explainable security checks, compares vendor names with a local approved register, and generates a human-review report.

## Target users
Small shop owners, micro and small businesses, and office administrators who handle supplier invoices.

## Dependencies and fallback
- Streamlit for the interface.
- Browser speech recognition for voice input; typed input is the fallback.
- Docker Compose for reproducible startup.
- PyMuPDF for PDF text extraction.
- Local rule-based checks and deterministic summary work without API keys.
- No external AI API is required for the demo version.

## Launch plan
Pilot with a small set of local businesses, demonstrate with synthetic invoices, collect feedback on language and invoice formats, then improve OCR and multilingual support.

## Safety
The prototype does not verify bank details, send emails, or make payments. All suspicious or uncertain results require human review.
