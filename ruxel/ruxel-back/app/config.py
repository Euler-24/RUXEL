import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")


def _bool(v: str) -> bool:
    return str(v).strip().lower() in ("1", "true", "oui", "yes")


class Config:
    """Lit le .env à chaque accès : pratique pour les tests."""
    @property
    def ia_key(self): return os.getenv("RODIUM_API_KEY", "")  # clé rd_sk_... du tableau de bord RodiumAi
    @property
    def ia_model(self): return os.getenv("RODIUM_MODEL", "anthropic/claude-sonnet-5-5")  # id « fournisseur/modèle » de RodiumAi
    @property
    def rodium_url(self): return os.getenv("RODIUM_BASE_URL", "https://api.rodiumai.io/v1").rstrip("/")
    @property
    def front_url(self): return os.getenv("FRONT_URL", "http://localhost:5173")
    @property
    def mode_secours(self): return _bool(os.getenv("MODE_SECOURS", "true"))
    @property
    def delai_etape(self): return float(os.getenv("DELAI_ETAPE", "0.8"))  # secondes entre étapes (démo)
    @property
    def store_path(self): return Path(os.getenv("STORE_PATH", BASE / "data" / "store.json"))
    @property
    def limite_ia(self): return int(os.getenv("LIMITE_IA_PAR_MIN", "20"))


config = Config()
