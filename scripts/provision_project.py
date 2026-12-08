#!/usr/bin/env python3
"""Provision the repository labels and GitHub Project used by this template."""

import argparse
import datetime
import json
import subprocess
import sys


LABELS = {
    "type: epic": "7057ff",
    "type: feature": "0075ca",
    "type: user story": "008672",
    "type: task": "c5def5",
    "type: test case": "bfdadc",
    "type: bug fix": "d73a4a",
}


def gh(*args, payload=None):
    result = subprocess.run(
        ["gh", *args],
        input=json.dumps(payload) if payload is not None else None,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout


def graphql(query, variables):
    response = json.loads(gh("api", "graphql", "--input", "-", payload={
        "query": query, "variables": variables,
    }))
    if response.get("errors"):
        raise RuntimeError(json.dumps(response["errors"]))
    return response["data"]


def create_field(project_id, name, data_type, **kwargs):
    query = """
    mutation($input: CreateProjectV2FieldInput!) {
      createProjectV2Field(input: $input) {
        projectV2Field { ... on ProjectV2Field { id } ... on ProjectV2IterationField { id }
          ... on ProjectV2SingleSelectField { id } }
      }
    }
    """
    graphql(query, {"input": {
        "projectId": project_id, "name": name, "dataType": data_type, **kwargs,
    }})
    print(f"Created field: {name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, help="Repository OWNER/NAME")
    parser.add_argument("--project-owner", help="Project owner, defaults to repository owner")
    parser.add_argument("--project-number", type=int, help="Resume an existing project")
    args = parser.parse_args()
    if len(args.repo.split("/")) != 2 or not all(args.repo.split("/")):
        parser.error("--repo must be OWNER/NAME")
    owner = args.project_owner or args.repo.split("/")[0]

    labels = json.loads(gh("label", "list", "--repo", args.repo, "--limit", "1000",
                           "--json", "name"))
    existing_labels = {label["name"].casefold() for label in labels}
    for name, color in LABELS.items():
        if name.casefold() not in existing_labels:
            gh("label", "create", name, "--repo", args.repo, "--color", color)
            print(f"Created label: {name}", flush=True)

    if args.project_number:
        project = json.loads(gh("project", "view", str(args.project_number),
                                "--owner", owner, "--format", "json"))
    else:
        project = json.loads(gh("project", "create", "--owner", owner,
                                "--title", f"{args.repo.split('/')[1]} Delivery",
                                "--format", "json"))
    number, project_id = project["number"], project["id"]
    print(f"Project: {project['url']} (resume with --project-number {number})", flush=True)

    query = """
    query($id: ID!) {
      node(id: $id) { ... on ProjectV2 {
        fields(first: 100) { nodes {
          ... on ProjectV2Field { name }
          ... on ProjectV2IterationField { name }
          ... on ProjectV2SingleSelectField { name }
        } }
      } }
    }
    """
    fields = graphql(query, {"id": project_id})["node"]["fields"]["nodes"]
    existing = {field.get("name") for field in fields}
    if "Sprint" not in existing:
        start = datetime.date.today()
        iterations = [
            {"title": f"Sprint {i + 1}", "startDate": (start + datetime.timedelta(days=14*i)).isoformat(),
             "duration": 14}
            for i in range(4)
        ]
        create_field(project_id, "Sprint", "ITERATION", iterationConfiguration={
            "startDate": start.isoformat(), "duration": 14, "iterations": iterations,
        })
    if "Priority" not in existing:
        create_field(project_id, "Priority", "SINGLE_SELECT", singleSelectOptions=[
            {"name": name, "color": color, "description": description}
            for name, color, description in [
                ("P0", "RED", "Critical"), ("P1", "ORANGE", "High"),
                ("P2", "YELLOW", "Medium"), ("P3", "BLUE", "Low"),
            ]
        ])
    if "Story points" not in existing:
        create_field(project_id, "Story points", "NUMBER")

    views = graphql("""
    query($id: ID!) {
      node(id: $id) { ... on ProjectV2 { views(first: 100) {
        nodes { name }
      } } }
    }
    """, {"id": project_id})["node"]["views"]["nodes"]
    existing_views = {view["name"] for view in views}
    for name, layout in [("Backlog", "TABLE_LAYOUT"), ("Sprint", "BOARD_LAYOUT"),
                         ("Roadmap", "ROADMAP_LAYOUT")]:
        if name not in existing_views:
            graphql("""
            mutation($input: CreateProjectV2ViewInput!) {
              createProjectV2View(input: $input) { projectV2View { id } }
            }
            """, {"input": {"projectId": project_id, "name": name, "layout": layout}})
            print(f"Created view: {name}", flush=True)

    query = """
    query($id: ID!, $owner: String!, $name: String!) {
      node(id: $id) { ... on ProjectV2 { repositories(first: 100) {
        nodes { nameWithOwner }
      } } }
      repository(owner: $owner, name: $name) { id }
    }
    """
    repo_owner, repo_name = args.repo.split("/")
    data = graphql(query, {"id": project_id, "owner": repo_owner, "name": repo_name})
    linked = {r["nameWithOwner"].casefold() for r in data["node"]["repositories"]["nodes"]}
    if args.repo.casefold() not in linked:
        graphql("""
        mutation($project: ID!, $repo: ID!) {
          linkProjectV2ToRepository(input: {projectId: $project, repositoryId: $repo}) {
            repository { nameWithOwner }
          }
        }
        """, {"project": project_id, "repo": data["repository"]["id"]})
        print(f"Linked repository: {args.repo}", flush=True)
    print("Configure auto-add and views as described in docs/projects.md.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, KeyError) as error:
        print(f"Provisioning failed: {error}", file=sys.stderr)
        sys.exit(1)
