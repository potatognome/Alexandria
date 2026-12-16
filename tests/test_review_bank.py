from pathlib import Path

from alexandria_workbench.repositories.review_bank import ReviewBankLoader


ROOT = Path(__file__).parents[1] / "canonical" / "review-bank"


def test_review_bank_discovers_initial_assets():
    loader = ReviewBankLoader(ROOT)

    categories = loader.load_categories()
    definitions = loader.load_definitions()
    profiles = loader.load_profiles()

    assert {item.id for item in categories} >= {
        "compliance",
        "structural",
        "uniqueness",
        "content",
        "provenance",
        "governance",
        "repository",
        "archival",
    }
    assert {item.id for item in definitions} >= {
        "udi-validation",
        "cmf-validation",
        "version-validation",
        "schema-validation",
        "kad-review",
        "agent-review",
        "provenance-review",
    }
    assert {item.id for item in profiles} >= {
        "basic-validation",
        "alexandria-review",
        "repository-audit",
    }
