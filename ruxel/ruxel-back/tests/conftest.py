import json
import os
import pytest
from fastapi.testclient import TestClient

os.environ.update(MODE_SECOURS="true", DELAI_ETAPE="0", RODIUM_API_KEY="", LIMITE_IA_PAR_MIN="1000")


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STORE_PATH", str(tmp_path / "store.json"))
    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def profils():
    from app.services import profile_service
    profile_service.charger_tous()
    return {d: profile_service.get(d) for d in profile_service.domaines()}
