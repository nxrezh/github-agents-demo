import os
import json
from openai import OpenAI
from github import Github

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
REPO_NAME = os.environ.get("REPO_NAME", "nxrezh/github-agents-demo")

gh = Github(GITHUB_TOKEN)
client = OpenAI(api_key=OPENAI_API_KEY)

# ── Tool functions ─────────────────────────────────────────────────────────────

def get_issue(issue_number: int) -> dict:
    repo = gh.get_repo(REPO_NAME)
    issue = repo.get_issue(issue_number)
    return {"title": issue.title, "body": issue.body}

def get_file_content(file_path: str) -> dict:
    repo = gh.get_repo(REPO_NAME)
    f = repo.get_contents(file_path)
    return {"content": f.decoded_content.decode("utf-8")}

def create_pull_request(title: str, body: str, file_path: str,
                        new_content: str, branch_name: str) -> dict:
    repo = gh.get_repo(REPO_NAME)
    sb = repo.get_branch("main")
    repo.create_git_ref(f"refs/heads/{branch_name}", sb.commit.sha)
    f = repo.get_contents(file_path, ref="main")
    repo.update_file(file_path, f"fix: {title}", new_content, f.sha, branch=branch_name)
    pr = repo.create_pull(title=title, body=body, head=branch_name, base="main")
    return {"pr_url": pr.html_url}

TOOL_FN_MAP = {
    "get_issue": get_issue,
    "get_file_content": get_file_content,
    "create_pull_request": create_pull_request,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_issue",
            "description": "Read a GitHub issue by number",
            "parameters": {
                "type": "object",
                "properties": {
                    "issue_number": {"type": "integer"}
                },
                "required": ["issue_number"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_file_content",
            "description": "Read a file from the GitHub repo",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string"}
                },
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_pull_request",
            "description": "Create a branch and open a pull request with the fix",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                    "file_path": {"type": "string"},
                    "new_content": {"type": "string"},
                    "branch_name": {"type": "string"}
                },
                "required": ["title", "body", "file_path", "new_content", "branch_name"]
            }
        }
    }
]

# ── Agent loop ─────────────────────────────────────────────────────────────────

def run_agent(issue_number: int):
    print(f"\n[Agent] Starting on issue #{issue_number} in {REPO_NAME}\n")

    messages = [{
        "role": "user",
        "content": (
            f"You are a GitHub agent. Fix issue #{issue_number} in repo '{REPO_NAME}'.\n"
            "Steps:\n"
            "1. Read the issue\n"
            "2. Read the relevant source file mentioned in the issue\n"
            "3. Write a fix\n"
            "4. Open a pull request with a clear description\n"
            f"Use branch name: agent/fix-issue-{issue_number}"
        )
    }]

    while True:
        response = client.chat.completions.create(
            model="gpt-4o",
            tools=TOOLS,
            messages=messages
        )

        msg = response.choices[0].message
        messages.append(msg)

        if response.choices[0].finish_reason == "stop":
            print(f"\n[Agent] {msg.content}")
            break

        for tool_call in (msg.tool_calls or []):
            fn_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            print(f"[Tool]   {fn_name}({args})")
            result = TOOL_FN_MAP[fn_name](**args)
            print(f"[Result] {result}\n")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    print("\n[Agent] Done.")

if __name__ == "__main__":
    run_agent(issue_number=1)
