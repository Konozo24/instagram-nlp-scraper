📄 Product Requirements Document (PRD)
🎯 1. Overview & Objective
The goal of this project is to build a high-performance, cost-free, self-hosted data ingestion microservice that extracts social media metrics, posts, and conversational text data (comments) into a centralized relational database.

This engine serves as Phase 1 (The Data Pipeline) of a larger predictive marketing and sentiment analysis dashboard. It avoids the heavy memory overhead of browser automation by utilizing native API emulation, allowing it to run sustainably on restrictive cloud infrastructure tiers.

2. Tech Stack
Runtime Environment: Docker Container running python:3.11-slim.

Hosting Target: Render.com (Free Tier: 512 MB RAM, 0.1 CPU, 15-minute HTTP timeout threshold).

Web Framework: FastAPI + Uvicorn (Asynchronous networking execution).

Scraping Engine: instagrapi (Internal Mobile API wrapper emulation).

Database Infrastructure: Supabase PostgreSQL (Persistent relational storage + native JSONB support).

3. Core Functional Requirements
F-1: Persistent State Session Management
The system must avoid authenticating directly via raw username and password on every operational sequence to minimize automated behavioral flags from Meta security gates.

Behavioral Flow:

System intercepts incoming request, boots up, and reads the app_config table on Supabase.

If active cookies exist, they are injected directly into the execution client.

If cookies are expired or absent, a fresh login sequence is triggered using credentials saved in .env.

Upon successful fresh authentication, cookies must be serialized immediately back into the database inside a JSONB format container.

F-2: Asynchronous Background Execution
Because loading comment fragments across multiple posts can take anywhere from 30 seconds to several minutes, the scraper must run decoupled from the HTTP client lifecycle.

The endpoints must yield an instantaneous 202 Initiated HTTP response payload upon receipt, spinning off the extraction lifecycle onto a safe background process thread via FastAPI's BackgroundTasks.

F-3: Structural Extraction Matrix (Target Parameters)
Profile Resolution: Must resolve human-readable usernames (e.g., anwaribrahim) into discrete numerical system IDs.

Post Metrics: Capture direct URLs, text captions, media types, accurate timestamps, absolute like counts, and absolute comment counts.

Comment Sub-matrix: Flatten conversational text blocks. Extract comment unique IDs, flat string data, comment owner names, comment creation timestamps, and individual comment like counts.

F-4: Anti-Detection & Throttling GuardsThe scraping engine must implement strict variable delays between requests to blend into baseline human traffic signatures.Internal request offsets must randomly vary within a safe runtime spectrum (5s to 12s minimum step cycles).

4. Data Architecture & Schema Rules 

To ensure maximum resilience against social media API changes, the pipeline utilizes a Hybrid Schema Architecture: critical querying fields are mapped to rigid relational database columns, while the complete, unedited payload from the platform is preserved natively inside a raw_payload JSONB column.