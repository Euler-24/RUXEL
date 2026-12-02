"""Appels Claude Sonnet 5.5 via RodiumAi (API compatible OpenAI) : JSON validé par Pydantic, un nouvel essai, puis réponse de secours. Délai max 15 s, cache par empreinte."""
import hashlib
import json
import re
import httpx
from ..config import BASE, config

PROMPTS = BASE / "app" / "prompts"
_cache: dict[str, dict] = {}


def _prompt(nom: str, variables: dict) -> str:
    texte = (PROMPTS / f"{nom}.txt").read_text(encoding="utf-8")
    for k, v in variables.items():
        texte = texte.replace(f"<<{k}>>", str(v))
    return texte


def _appeler(prompt: str) -> str:
    r = httpx.post(f"{config.rodium_url}/chat/completions", timeout=15,
                   headers={"Authorization": f"Bearer {config.ia_key}"},
                   json={"model": config.ia_model, "messages": [{"role": "user", "content": prompt}],
                         "temperature": 0.4, "max_tokens": 4096})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def _json(texte: str) -> dict:
    texte = re.sub(r"^```(?:json)?|```$", "", texte.strip(), flags=re.M).strip()
    return json.loads(texte)


def generer(nom: str, variables: dict, modele, secours, verifier=None) -> dict:
    """Retourne un dict validé. Toute erreur (réseau, JSON, validation) bascule sur `secours()`."""
    cle = hashlib.sha256((nom + json.dumps(variables, sort_keys=True, ensure_ascii=False)).encode()).hexdigest()
    if cle in _cache:
        return _cache[cle]
    if config.mode_secours or not config.ia_key:
        return modele.model_validate(secours()).model_dump()
    for _ in range(2):  # un essai + un nouvel essai
        try:
            obj = modele.model_validate(_json(_appeler(_prompt(nom, variables)))).model_dump()
            if verifier:
                obj = verifier(obj)
            _cache[cle] = obj
            return obj
        except Exception:
            continue
    return modele.model_validate(secours()).model_dump()
