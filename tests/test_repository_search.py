from pathlib import Path

from alexandria_workbench.models.artifacts import Repository
from alexandria_workbench.repositories.local_repository import find_artifacts


def test_local_repository_finds_cmfyaml(tmp_path: Path):
    artifact = tmp_path / "artifact.yaml"
    artifact.write_text(
        """
id: sample
udi: udi:example:artifact:sample
kind: schema
version: 1.0.0
tenant: null
source:
  author: Test
metadata:
  name: Sample Artifact
relations: {}
validation:
  status: valid
notes: []
content: {}
""".strip(),
        encoding="utf-8",
    )
    repository = Repository("example", "Example", tmp_path)

    artifacts = find_artifacts(repository)

    assert len(artifacts) == 1
    assert artifacts[0].udi == "udi:example:artifact:sample"
    assert artifacts[0].title == "Sample Artifact"
