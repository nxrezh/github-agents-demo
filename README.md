# GitHub Agents Demo

A POC demonstrating two types of GitHub agents:

1. **GitHub Actions as Agent** — AI-powered PR reviewer that auto-comments on every PR
2. **Custom AI Agent** — Autonomous agent that reads a GitHub issue and opens a PR with a fix

## Setup

```bash
pip install openai PyGithub
export GITHUB_TOKEN=your_token
export OPENAI_API_KEY=your_key
export REPO_NAME=nxrezh/github-agents-demo
```

## Run the Custom Agent

```bash
python github_agent.py
```
