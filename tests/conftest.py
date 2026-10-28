from pathlib import Path

import pytest

from spk import model
from spk.data.repository import demo_repository, synthetic_repository

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def trained():
    return model.load(ROOT / "models")


@pytest.fixture(scope="session")
def synthetic():
    return synthetic_repository().load()


@pytest.fixture(scope="session")
def demo():
    return demo_repository().load()
