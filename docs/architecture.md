# Architecture Overview

This document describes the high-level architecture for the AI Kubernetes Troubleshooting Agent.

## Flow

1. User clicks **Investigate Cluster** in the frontend.
2. Frontend calls the FastAPI backend.
3. Backend orchestrates Kubernetes data collection.
4. AI agent analyzes cluster state via OpenRouter.
5. Diagnosis (root cause + suggested fix) is returned to the frontend.

## Components

| Layer              | Technology | Purpose                          |
|-------------------|------------|----------------------------------|
| Frontend          | Next.js    | User interface                   |
| Orchestrator      | FastAPI    | API and workflow coordination    |
| Investigation     | Python     | kubectl / cluster inspection     |
| AI Reasoning      | OpenRouter | LLM-based root cause analysis    |

## Notes

- This is **not** a Kubernetes controller or operator.
- Investigation runs on-demand when triggered by the user.
