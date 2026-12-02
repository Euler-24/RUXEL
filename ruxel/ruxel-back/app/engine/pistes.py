"""Variations testées pour proposer des pistes d'amélioration."""
from .core import clamp, spec_role


def tester(profil: dict, vals: dict, base: int, cout_unitaire: float, evaluer) -> list[dict]:
    essais = [("prix", lambda v: v * 0.8, "Prix −20 %"), ("marketing", lambda v: v * 1.5, "Marketing +50 %"), ("quantite", lambda v: v * 0.5, "Production −50 %")]
    out = []
    for role, f, titre in essais:
        spec = spec_role(profil, role)
        if not spec:
            continue
        v = dict(vals)
        lo = spec.get("min", cout_unitaire if role == "prix" else 0)
        v[spec["id"]] = clamp(f(vals[spec["id"]]) if vals[spec["id"]] else spec.get("max", 0) * 0.1, lo, spec.get("max", float("inf")))
        score = evaluer(v)
        if score > base:
            out.append({"changement": titre, "score": score})
    return sorted(out, key=lambda x: -x["score"])[:3]
