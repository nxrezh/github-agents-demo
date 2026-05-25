import os
from openai import OpenAI
from github import Github

diff = open("pr_diff.txt").read()

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
gh = Github(os.environ["GITHUB_TOKEN"])
repo = gh.get_repo(os.environ["REPO"])
pr = repo.get_pull(int(os.environ["PR_NUMBER"]))

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{
        "role": "user",
        "content": (
            "You are a senior code reviewer. Review this PR diff and provide:\n"
            "1. A brief summary of what changed\n"
            "2. Any bugs or issues found\n"
            "3. Suggestions for improvement\n"
            "4. Verdict: APPROVE, REQUEST CHANGES, or COMMENT\n\n"
            f"Diff:\n{diff[:8000]}"
        )
    }]
)

review = response.choices[0].message.content
comment = f"## AI Code Review (GPT-4o)\n\n{review}"
pr.create_issue_comment(comment)
print("Review posted.")
