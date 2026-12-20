import requests

API = "https://api.github.com"


class GitHubClient:
    def __init__(self, repo, token):
        self.repo = repo
        self.headers = {
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def get_diff(self, pr):
        r = requests.get(
            f"{API}/repos/{self.repo}/pulls/{pr}",
            headers={**self.headers, "Accept": "application/vnd.github.v3.diff"},
            timeout=30,
        )
        r.raise_for_status()
        return r.text

    def post_comment(self, pr, body):
        r = requests.post(
            f"{API}/repos/{self.repo}/issues/{pr}/comments",
            headers=self.headers,
            json={"body": body},
            timeout=30,
        )
        r.raise_for_status()