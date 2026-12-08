import contextlib
import io
import json
import sys
import unittest
from unittest.mock import patch

from scripts import provision_project as provision


class ProvisionTests(unittest.TestCase):
    def run_provision(self, existing_fields, existing_views, linked_repositories):
        created = []
        commands = []

        def fake_gh(*args, **kwargs):
            commands.append(args)
            if args[:2] == ("label", "list"):
                return json.dumps([{"name": name} for name in provision.LABELS])
            if args[:2] == ("project", "view"):
                return json.dumps({"number": 7, "id": "project-id", "url": "https://example.invalid"})
            raise AssertionError(args)

        def fake_graphql(query, variables):
            if "createProjectV2Field" in query or "createProjectV2View" in query:
                created.append(variables["input"])
                return {}
            if "linkProjectV2ToRepository" in query:
                created.append(variables)
                return {}
            if "fields(first:" in query:
                return {"node": {"fields": {"nodes": [{"name": n} for n in existing_fields]}}}
            if "views(first:" in query:
                return {"node": {"views": {"nodes": [{"name": n} for n in existing_views]}}}
            if "repositories(first:" in query:
                return {"node": {"repositories": {"nodes": [
                    {"nameWithOwner": n} for n in linked_repositories
                ]}}, "repository": {"id": "repo-id"}}
            raise AssertionError(query)

        with patch.object(sys, "argv", ["provision", "--repo", "owner/repo",
                                       "--project-number", "7"]), \
             patch.object(provision, "gh", fake_gh), \
             patch.object(provision, "graphql", fake_graphql), \
             contextlib.redirect_stdout(io.StringIO()):
            provision.main()
        return created, commands

    def test_resume_creates_missing_resources_and_links_repository(self):
        created, _ = self.run_provision([], [], [])
        fields = {item["name"]: item for item in created if "dataType" in item}
        self.assertEqual(set(fields), {"Sprint", "Priority", "Story points"})
        iterations = fields["Sprint"]["iterationConfiguration"]["iterations"]
        self.assertEqual(len(iterations), 4)
        self.assertEqual(iterations[0]["duration"], 14)
        self.assertEqual({item["name"] for item in created if "layout" in item},
                         {"Backlog", "Sprint", "Roadmap"})
        self.assertIn({"project": "project-id", "repo": "repo-id"}, created)

    def test_resume_does_not_duplicate_existing_resources(self):
        created, commands = self.run_provision(
            ["Sprint", "Priority", "Story points"],
            ["Backlog", "Sprint", "Roadmap"], ["OWNER/REPO"],
        )
        self.assertEqual(created, [])
        self.assertEqual(len(commands), 2)


if __name__ == "__main__":
    unittest.main()
