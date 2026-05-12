# Shared Agent Utilities

This directory contains utility files and shared configurations used across multiple AI agents.

## Contents
- **`llm_setup.py`**: Initializes the `ChatBedrock` client. All agents should import `get_bedrock_llm()` from this file to ensure they are using the centrally configured model (e.g., Amazon Nova Pro) and temperature settings.
