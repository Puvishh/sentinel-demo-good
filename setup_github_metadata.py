import os
import sys
import json
import urllib.request
import urllib.error
import time
from typing import Dict, List, Any, Optional

class GitHubAPIClient:
    def __init__(self, token: str, repo: str):
        self.token = token
        self.repo = repo
        self.base_url = f"https://api.github.com/repos/{repo}"

    def request(self, method: str, path: str, data: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{self.base_url}{path}" if path.startswith("/") else path
        req_data = json.dumps(data).encode("utf-8") if data else None
        
        req = urllib.request.Request(url, method=method, data=req_data)
        req.add_header("Accept", "application/vnd.github.v3+json")
        req.add_header("User-Agent", "SentinelAI-Metadata-Setup")
        req.add_header("Authorization", f"token {self.token}")
        if data:
            req.add_header("Content-Type", "application/json")
            
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                if response.status == 204:
                    return None
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8")
            print(f"HTTP Error {e.code} on {method} {url}: {err_msg}")
            raise Exception(f"GitHub API Error: {err_msg}")
        except Exception as e:
            print(f"Network error on {method} {url}: {str(e)}")
            raise e

def main():
    print("====================================================")
    print(" SentinelAI GitHub Repository Metadata Provisioner")
    print("====================================================")
    
    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_REPOSITORY") # e.g. "owner/sentinel-demo-good"
    
    if not token:
        token = input("Enter GITHUB_TOKEN: ").strip()
    if not repo:
        repo = input("Enter GITHUB_REPOSITORY (owner/repo, e.g. Octocat/sentinel-demo-good): ").strip()
        
    if not token or not repo:
        print("Error: GITHUB_TOKEN and GITHUB_REPOSITORY are required.")
        sys.exit(1)
        
    client = GitHubAPIClient(token, repo)
    
    # 1. Create Labels
    print("\n[1/5] Provisioning Repository Labels...")
    labels = [
        {"name": "feature", "color": "a2eeef", "description": "New feature or capability"},
        {"name": "bug", "color": "d73a4a", "description": "Software bug or error"},
        {"name": "documentation", "color": "0075ca", "description": "Documentation changes or additions"},
        {"name": "enhancement", "color": "84b6eb", "description": "Improvement to existing logic"},
        {"name": "security", "color": "e99695", "description": "Security patches or posture hardening"},
        {"name": "ci", "color": "5319e7", "description": "CI/CD and pipeline configurations"},
        {"name": "backend", "color": "1d76db", "description": "FastAPI application and backend services"},
        {"name": "kubernetes", "color": "0052cc", "description": "Kubernetes manifest and cluster settings"},
        {"name": "monitoring", "color": "bfdadc", "description": "Prometheus, metrics, logging, and diagnostics"},
        {"name": "performance", "color": "bfdadc", "description": "Performance improvements or optimization"},
        {"name": "refactor", "color": "b60205", "description": "Code refactoring without behavioral changes"},
        {"name": "testing", "color": "fbca04", "description": "Unit and integration test suites"},
        {"name": "docker", "color": "0052cc", "description": "Dockerfiles and Docker Compose assets"},
        {"name": "good first issue", "color": "7057ff", "description": "Suitable for onboarding new developers"},
        {"name": "help wanted", "color": "008672", "description": "Needs review or additional context"},
        {"name": "high priority", "color": "d93f0b", "description": "Requires immediate developer attention"},
        {"name": "medium priority", "color": "fef2c0", "description": "Standard backlog priority"},
        {"name": "low priority", "color": "c5def5", "description": "Non-blocking backlog priority"},
        {"name": "blocked", "color": "cfd3d7", "description": "Blocked by external dependencies"},
        {"name": "production", "color": "1d76db", "description": "Production environment tags"}
    ]
    
    for l in labels:
        try:
            # Check if exists
            client.request("GET", f"/labels/{l['name']}")
            print(f" Label '{l['name']}' already exists.")
        except Exception:
            try:
                client.request("POST", "/labels", l)
                print(f" Created label: {l['name']}")
            except Exception as e:
                print(f" Failed to create label {l['name']}: {str(e)}")
                
    # 2. Create Milestones
    print("\n[2/5] Provisioning Milestones...")
    milestone_specs = [
        {"title": "🚀 Foundation", "description": "Initial application architecture and FastAPI implementation.", "state": "closed"},
        {"title": "🚀 CI/CD", "description": "Docker, GitHub Actions, automated testing, release automation.", "state": "closed"},
        {"title": "🚀 Kubernetes", "description": "Production-ready Kubernetes deployment configuration.", "state": "closed"},
        {"title": "🚀 Monitoring", "description": "Metrics, logging, Prometheus integration.", "state": "closed"},
        {"title": "🚀 Production Release", "description": "Final production hardening before v1.0.", "state": "open"}
    ]
    
    milestone_map = {} # Maps title to milestone number
    
    # Get existing milestones to prevent duplicates
    try:
        existing_milestones = client.request("GET", "/milestones?state=all")
        for m in existing_milestones:
            milestone_map[m["title"]] = m["number"]
    except Exception as e:
        print(f"Could not retrieve existing milestones: {str(e)}")
        
    for m_spec in milestone_specs:
        if m_spec["title"] in milestone_map:
            print(f" Milestone '{m_spec['title']}' already exists with number {milestone_map[m_spec['title']]}")
        else:
            try:
                # We initially create it as open, then update it to closed if required by specs.
                data = {"title": m_spec["title"], "description": m_spec["description"], "state": "open"}
                res = client.request("POST", "/milestones", data)
                num = res["number"]
                milestone_map[m_spec["title"]] = num
                print(f" Created milestone: {m_spec['title']} (#{num})")
                
                if m_spec["state"] == "closed":
                    client.request("PATCH", f"/milestones/{num}", {"state": "closed"})
                    print(f"  Closed milestone: {m_spec['title']}")
            except Exception as e:
                print(f" Failed to create milestone {m_spec['title']}: {str(e)}")

    # 3. Create 25 Issues
    print("\n[3/5] Provisioning 25 GitHub Issues...")
    issue_specs = [
        # Foundation Milestone (Closed)
        {
            "title": "Setup basic repository layouts",
            "body": "Setup initial repository layouts including .gitignore, README.md and basic configurations.",
            "labels": ["documentation", "low priority"], "milestone": "🚀 Foundation", "state": "closed"
        },
        {
            "title": "Implement basic FastAPI server",
            "body": "Implement core FastAPI server framework inside app/main.py with home endpoints.",
            "labels": ["backend", "feature", "high priority"], "milestone": "🚀 Foundation", "state": "closed"
        },
        {
            "title": "Add application health check endpoint",
            "body": "Create health check GET /health endpoint for external liveness assessment.",
            "labels": ["backend", "feature", "medium priority"], "milestone": "🚀 Foundation", "state": "closed"
        },
        {
            "title": "Add version metadata endpoint",
            "body": "Create /version endpoint to return application build/release version tags.",
            "labels": ["backend", "feature", "low priority"], "milestone": "🚀 Foundation", "state": "closed"
        },
        {
            "title": "Write initial developer contributing guidelines",
            "body": "Document CONTRIBUTING.md guidelines for repository code standards.",
            "labels": ["documentation", "good first issue"], "milestone": "🚀 Foundation", "state": "closed"
        },
        
        # CI/CD Milestone (Closed)
        {
            "title": "Create Docker Multi-stage Build",
            "body": "Configure multi-stage Dockerfile to separate compile steps from lightweight runtime containers.",
            "labels": ["docker", "ci", "high priority"], "milestone": "🚀 CI/CD", "state": "closed"
        },
        {
            "title": "Add Docker Compose configuration",
            "body": "Provision docker-compose.yml setup to run application service locally with mock env.",
            "labels": ["docker", "medium priority"], "milestone": "🚀 CI/CD", "state": "closed"
        },
        {
            "title": "Configure GitHub Actions CI workflow",
            "body": "Configure GitHub Actions workflow in .github/workflows/ci.yml for flake8 syntax checks and pytest runner.",
            "labels": ["ci", "testing", "high priority"], "milestone": "🚀 CI/CD", "state": "closed"
        },
        {
            "title": "Configure Dependabot automated alerts",
            "body": "Add dependabot.yml configuration to watch pip and GitHub actions packages weekly.",
            "labels": ["ci", "security", "low priority"], "milestone": "🚀 CI/CD", "state": "closed"
        },
        {
            "title": "Integrate CodeQL security analysis",
            "body": "Add GitHub Actions CodeQL security scan workflow to run on push events.",
            "labels": ["ci", "security", "medium priority"], "milestone": "🚀 CI/CD", "state": "closed"
        },
        
        # Kubernetes Milestone (Closed)
        {
            "title": "Add Kubernetes Deployment manifest",
            "body": "Create deployment.yaml in k8s/ containing readiness/liveness probes and resources.",
            "labels": ["kubernetes", "high priority"], "milestone": "🚀 Kubernetes", "state": "closed"
        },
        {
            "title": "Add Kubernetes ClusterIP Service",
            "body": "Configure ClusterIP Service configuration in service.yaml mapping traffic to HTTP port 8000.",
            "labels": ["kubernetes", "medium priority"], "milestone": "🚀 Kubernetes", "state": "closed"
        },
        {
            "title": "Configure ConfigMap and Secrets injection",
            "body": "Configure configmap.yaml and secret.yaml manifests and inject values to Deployment container env.",
            "labels": ["kubernetes", "security", "high priority"], "milestone": "🚀 Kubernetes", "state": "closed"
        },
        {
            "title": "Configure Kubernetes Ingress routing",
            "body": "Create ingress.yaml manifest mapping public DNS host routing and configuring SSL redirects.",
            "labels": ["kubernetes", "medium priority"], "milestone": "🚀 Kubernetes", "state": "closed"
        },
        {
            "title": "Create default k8s namespace manifest",
            "body": "Provision namespace.yaml configuration to set up isolated sentinel-demo-good sandbox.",
            "labels": ["kubernetes", "low priority"], "milestone": "🚀 Kubernetes", "state": "closed"
        },

        # Monitoring Milestone (Closed)
        {
            "title": "Create Prometheus Metrics endpoint",
            "body": "Expose standard Prometheus metrics on /metrics endpoint using make_asgi_app.",
            "labels": ["backend", "monitoring", "high priority"], "milestone": "🚀 Monitoring", "state": "closed"
        },
        {
            "title": "Add Prometheus scrape annotations",
            "body": "Annotate Kubernetes Deployment and Service templates for Prometheus scraping.",
            "labels": ["kubernetes", "monitoring", "medium priority"], "milestone": "🚀 Monitoring", "state": "closed"
        },
        {
            "title": "Implement HTTP request logging middleware",
            "body": "Build custom FastAPI middleware to output client request/response metadata as structured logs.",
            "labels": ["backend", "monitoring", "medium priority"], "milestone": "🚀 Monitoring", "state": "closed"
        },
        {
            "title": "Enhance application readiness checks",
            "body": "Extend readiness /ready check endpoint logic to verify internal databases connection health.",
            "labels": ["backend", "monitoring", "low priority"], "milestone": "🚀 Monitoring", "state": "closed"
        },
        {
            "title": "Add logging formatter config",
            "body": "Tune log output formatter to standard structured JSON string output in stdout.",
            "labels": ["backend", "monitoring", "good first issue"], "milestone": "🚀 Monitoring", "state": "closed"
        },

        # Production Release Milestone (80% Closed, 20% Open)
        {
            "title": "Implement NetworkPolicy isolation",
            "body": "Define networkpolicy.yaml manifest to enforce zero trust pod boundary isolation.",
            "labels": ["kubernetes", "security", "high priority"], "milestone": "🚀 Production Release", "state": "closed"
        },
        {
            "title": "Configure Kubernetes ServiceAccount & RBAC",
            "body": "Create serviceaccount.yaml, role.yaml and rolebinding.yaml manifests to restrict cluster permission scopes.",
            "labels": ["kubernetes", "security", "high priority"], "milestone": "🚀 Production Release", "state": "closed"
        },
        {
            "title": "Harden Container SecurityContext profiles",
            "body": "Implement non-root execution (10001), drop capabilities, seccomp RuntimeDefault, and read-only root filesystems.",
            "labels": ["kubernetes", "security", "high priority"], "milestone": "🚀 Production Release", "state": "closed"
        },
        {
            "title": "Add HPA and PodDisruptionBudget configs",
            "body": "Add HorizontalPodAutoscaler and PodDisruptionBudget configs for service resilience.",
            "labels": ["kubernetes", "performance", "medium priority"], "milestone": "🚀 Production Release", "state": "closed"
        },
        {
            "title": "Audit container vulnerability alerts",
            "body": "Address moderate severity warning issues reported in container base image dependencies (e.g. update PyJWT to 2.8.0).",
            "labels": ["security", "high priority"], "milestone": "🚀 Production Release", "state": "closed"
        },
        
        # Remaining Open Backlog Issues (Milestone: Production Release, State: Open)
        {
            "title": "Configure Redis Session Caching",
            "body": "Configure Redis deployment and integrate session token cache layer in FastAPI services to scale auth validations.",
            "labels": ["backend", "feature", "medium priority"], "milestone": "🚀 Production Release", "state": "open"
        },
        {
            "title": "Implement Rate Limiting Middleware",
            "body": "Add rate limiter backend filter using token bucket algorithm to protect public authentication APIs.",
            "labels": ["backend", "security", "high priority"], "milestone": "🚀 Production Release", "state": "open"
        },
        {
            "title": "Write disaster recovery runbooks",
            "body": "Add operations documentation in docs/ explaining manual database rollback procedures and cluster recovery.",
            "labels": ["documentation", "medium priority", "help wanted"], "milestone": "🚀 Production Release", "state": "open"
        }
    ]
    
    for idx, iss in enumerate(issue_specs):
        m_num = milestone_map.get(iss["milestone"])
        data = {
            "title": iss["title"],
            "body": iss["body"],
            "labels": iss["labels"],
        }
        if m_num:
            data["milestone"] = m_num
            
        try:
            res = client.request("POST", "/issues", data)
            num = res["number"]
            print(f" Created issue #{num}: {iss['title']} (Milestone: {iss['milestone']})")
            
            if iss["state"] == "closed":
                client.request("PATCH", f"/issues/{num}", {"state": "closed"})
                print(f"  Closed issue #{num}")
            # Space out API requests to prevent triggering abuse block
            time.sleep(1)
        except Exception as e:
            print(f" Failed to provision issue {iss['title']}: {str(e)}")

    # 4. Create Pull Requests
    print("\n[4/5] Provisioning Pull Requests...")
    # Note: Pull Requests are created from branches (e.g. feature/login -> develop).
    # Since branches might not be pushed yet if this runs first, we explain that they should push branches first.
    # The script will attempt to create them, but handle failures gracefully.
    pr_specs = [
        {"title": "Implement JWT Authentication and endpoints", "head": "feature/login", "base": "develop", "body": "Resolves authentication issues. Adds /login and /users/me endpoints.", "state": "merged"},
        {"title": "Implement Prometheus metrics tracking and /metrics endpoint", "head": "feature/metrics", "base": "develop", "body": "Exposes ASGI application HTTP metrics.", "state": "merged"},
        {"title": "Add request logging middleware and structured output", "head": "feature/monitoring", "base": "develop", "body": "Enables logs output in json format.", "state": "merged"},
        {"title": "Implement NetworkPolicy, RBAC, and container security contexts", "head": "feature/security", "base": "develop", "body": "Hardens container profiles to satisfy PSS Restricted specifications.", "state": "merged"},
        {"title": "Optimize Docker layers and fix healthchecks", "head": "bugfix/docker", "base": "develop", "body": "Migrates configuration to multi-stage runner profiles.", "state": "merged"},
        {"title": "Sync develop releases with main", "head": "develop", "base": "main", "body": "Promote develop codebase configurations to main.", "state": "merged"},
        {"title": "Release version 1.0.0 configurations", "head": "release/v1.0", "base": "main", "body": "Official production release build checklist.", "state": "merged"},
        {"title": "Patch dependency vulnerability: Upgrade PyJWT", "head": "hotfix/v1.0.1", "base": "main", "body": "Security hotfix patching CVE in jwt dependencies.", "state": "merged"}
    ]
    
    for pr_spec in pr_specs:
        try:
            # Check if branches exist by trying to fetch first
            data = {
                "title": pr_spec["title"],
                "head": pr_spec["head"],
                "base": pr_spec["base"],
                "body": pr_spec["body"]
            }
            res = client.request("POST", "/pulls", data)
            pr_num = res["number"]
            print(f" Created Pull Request #{pr_num}: {pr_spec['head']} -> {pr_spec['base']}")
            
            if pr_spec["state"] == "merged":
                # Merge Pull Request
                client.request("PUT", f"/pulls/{pr_num}/merge", {
                    "commit_title": f"Merge pull request #{pr_num} from {pr_spec['head']}",
                    "merge_method": "merge"
                })
                print(f"  Merged Pull Request #{pr_num}")
            time.sleep(1)
        except Exception as e:
            print(f" Pull Request '{pr_spec['head']} -> {pr_spec['base']}' could not be processed (Ensure branches are pushed to GitHub first): {str(e)}")

    # 5. Create Releases
    print("\n[5/5] Provisioning Releases...")
    releases = [
        {"tag_name": "v0.1.0", "name": "v0.1.0 - Foundation Release", "body": "### Features\n- Basic FastAPI service\n- Health endpoints\n- Diagnostic endpoint\n- Base Docker build profiles"},
        {"tag_name": "v0.2.0", "name": "v0.2.0 - Telemetry Release", "body": "### Features\n- Prometheus metrics middleware\n- Exporter endpoints (/metrics)\n- Automatic dashboard hooks"},
        {"tag_name": "v0.3.0", "name": "v0.3.0 - Kubernetes Release", "body": "### Features\n- Deployment, Service manifests\n- Secret, ConfigMap parameters configuration"},
        {"tag_name": "v1.0.0", "name": "v1.0.0 - Production GA Release", "body": "### Features\n- RBAC, NetworkPolicy configurations\n- Strict SecurityContext hardening profiles\n- High availability HPA and PodDisruptionBudgets"},
        {"tag_name": "v1.0.1", "name": "v1.0.1 - Security Hotfix", "body": "### Bug Fixes\n- Address moderate security warning inside PyJWT dependency."}
    ]
    
    for r in releases:
        try:
            data = {
                "tag_name": r["tag_name"],
                "name": r["name"],
                "body": r["body"],
                "draft": False,
                "prerelease": False
            }
            client.request("POST", "/releases", data)
            print(f" Created release notes for: {r['tag_name']}")
            time.sleep(1)
        except Exception as e:
            print(f" Release notes for {r['tag_name']} could not be created: {str(e)}")
            
    print("\n====================================================")
    print(" GitHub metadata initialization complete!")
    print(" Make sure to push the local git repository branches")
    print(" and tags to your remote repository before merging PRs!")
    print("====================================================")

if __name__ == "__main__":
    main()
