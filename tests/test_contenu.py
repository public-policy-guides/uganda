"""Garde-fous minimaux du contenu publié (sans rendu, sans réseau)."""

import json
import re
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
PUBLIC = [p for p in (RACINE / "site").rglob("*")
          if p.suffix in {".qmd", ".json"} and "_site" not in p.parts and ".quarto" not in p.parts
          and "_gen" not in p.parts]
SECONDAIRES = re.compile(r"southmod|ugamod|unu-wider|taxdev|\bey\b|@ey-|kaa\.co\.ug|mrt\.tax/insights", re.I)


def _yml(nom):
    return yaml.safe_load((RACINE / "dispositifs" / nom).read_text(encoding="utf-8"))


def _texte(volume, fichier):
    return (RACINE / "site" / "en" / volume / fichier).read_text(encoding="utf-8")


def test_dispositifs_lisibles():
    for p in sorted((RACINE / "dispositifs").glob("*.yml")):
        assert isinstance(yaml.safe_load(p.read_text(encoding="utf-8")), dict), p.name


def test_references_valides_et_uniques():
    for p in sorted((RACINE / "site").glob("*/*/references.json")):
        ids = [r["id"] for r in json.loads(p.read_text(encoding="utf-8"))]
        assert len(ids) == len(set(ids)), p


def test_citations_resolues():
    for p in sorted((RACINE / "site").glob("*/*/references.json")):
        ids = {r["id"] for r in json.loads(p.read_text(encoding="utf-8"))}
        for qmd in p.parent.glob("_*.qmd"):
            cles = set(re.findall(r"@(ug-[a-z0-9-]+[a-z0-9])", qmd.read_text(encoding="utf-8")))
            assert cles <= ids, (qmd.name, cles - ids)


def test_pas_de_source_secondaire_publique():
    fautifs = [str(p.relative_to(RACINE)) for p in PUBLIC if SECONDAIRES.search(p.read_text(encoding="utf-8"))]
    assert not fautifs, fautifs


def _impot(revenu, bareme):
    total = 0.0
    for i, (seuil, taux) in enumerate(bareme):
        haut = bareme[i + 1][0] if i + 1 < len(bareme) else float("inf")
        if revenu > seuil:
            total += (min(revenu, haut) - seuil) * taux
    return total


def _lst(mensuel):
    d = _yml("local-service-tax.yml")["parametres"][0]["valeurs"]["2008-07-07"]
    bornes = [200_000, 300_000, 400_000, 500_000, 600_000, 700_000, 800_000, 900_000, 1_000_000]
    if mensuel <= 100_000:
        return 0
    for i, haut in enumerate(bornes, start=1):
        if mensuel <= haut:
            return d[f"t{i:02d}"]
    return d["t10"]


def _pct(x):
    """Pourcentage à une décimale, arrondi au plus proche (moitié vers le haut), comme une publication."""
    from decimal import ROUND_HALF_UP, Decimal
    return f"{(Decimal(str(round(x, 10))) * 100).quantize(Decimal('0.1'), ROUND_HALF_UP)}%"


def test_cas_types_conformes_aux_dispositifs():
    """Le tableau des cas-types suit les barèmes de income-tax.yml et local-service-tax.yml."""
    v = _yml("income-tax.yml")["parametres"][0]["valeurs"]
    texte = _texte("income-tax", "_income_tax.qmd")
    for salaire in (300_000, 500_000, 1_000_000, 5_000_000):
        avant = _impot(12 * salaire, v["2012-07-01"]) / 12
        apres = _impot(12 * salaire, v["2026-07-01"]) / 12
        ligne = f"| {salaire:,} | {avant:,.0f} | {_pct(avant / salaire)} | {apres:,.0f} | {_pct(apres / salaire)} |"
        assert ligne in texte, ligne
        meme = _lst(salaire) == _lst(salaire - avant) == _lst(salaire - apres)
        assert meme == (salaire != 1_000_000), salaire  # LST : seul 1 000 000 change de tranche (texte)
    avant = _impot(12_000_000, v["2012-07-01"]) / 12
    apres = _impot(12_000_000, v["2026-07-01"]) / 12
    phrase = (f"is {_lst(1_000_000):,} shillings on gross salary; net of PAYE, it is {_lst(1_000_000 - avant):,} under "
              f"the 2012 schedule and {_lst(1_000_000 - apres):,} under\nthe 2026 schedule")
    assert phrase in texte, phrase


def test_bareme_mensuel_conforme_au_dispositif():
    v = _yml("income-tax.yml")["parametres"][0]["valeurs"]
    texte = _texte("income-tax", "_income_tax.qmd")
    for date in ("2012-07-01", "2026-07-01"):
        for seuil, _ in v[date][1:]:
            assert f"{seuil // 12:,}" in texte, (date, seuil)


def test_cotisations_nssf_conformes_au_dispositif():
    p = {x["id"]: x["valeurs"]["2022-01-07"] for x in _yml("nssf.yml")["parametres"]}
    total, salarie = p["taux_cotisation_standard"], p["taux_part_salariale"]
    texte = _texte("pension-contributions", "_pensions.qmd")
    for salaire in (500_000, 1_000_000, 5_000_000):
        ligne = (f"| {salaire:,} | {salaire * salarie:,.0f} | {salaire * (total - salarie):,.0f} "
                 f"| {salaire * total:,.0f} |")
        assert ligne in texte, ligne


def test_tva_conforme_au_dispositif():
    p = {x["id"]: x["valeurs"] for x in _yml("vat.yml")["parametres"]}
    texte = _texte("vat", "_vat.qmd")
    assert f"{p['taux_normal']['2005-07-01']:.0%}" in texte
    for seuil in p["seuil_immatriculation"].values():
        assert f"{seuil // 1_000_000:,}" in texte, seuil


def test_scg_conforme_au_dispositif():
    p = {x["id"]: x["valeurs"]["2019-07-01"] for x in _yml("senior-citizens-grant.yml")["parametres"]}
    texte = _texte("senior-citizens-grant", "_senior_citizens_grant.qmd")
    assert f"{p['montant_mensuel']:,} shillings" in texte
    assert f"aged {p['age_eligibilite']} and above" in texte or f"{p['age_eligibilite']} and above" in texte


def _cache(serie):
    lignes = (RACINE / "data" / "seriescache" / f"{serie}.csv").read_text(encoding="utf-8").splitlines()[1:]
    return {l.split(",")[0]: float(l.split(",")[1]) for l in lignes}


def test_rendement_chiffres_du_texte():
    """Les montants du rendement cités dans les chapitres sont ceux du cache (Q143 a)."""
    tva, paye, rf = _cache("ug-vat-rsa"), _cache("ug-paye-rsa"), _cache("ug-tax-revenue-rsa")
    assert (tva["1997"], tva["2025"]) == (213.7, 8160.7)
    assert (paye["1998"], paye["2025"]) == (48.4, 5385.6)
    assert round(100 * tva["2025"] / rf["2025"], 1) == 27.6
    assert round(100 * paye["2025"] / rf["2025"], 1) == 18.2
    vat, pit = _texte("vat", "_vat.qmd"), _texte("income-tax", "_income_tax.qmd")
    assert "8,160.7 billion shillings" in vat and "{{< include _gen/vat-yield-rendement.md >}}" in vat
    assert "5,385.6 billion shillings" in pit and "{{< include _gen/pit-yield-rendement.md >}}" in pit


def test_rendement_bases_anciennes_du_texte():
    """Les ratios et PIB des bases 1997/98 et 2002 cités dans les chapitres sont ceux du cache (27/12)."""
    tva, paye = _cache("ug-vat-rsa"), _cache("ug-paye-rsa")
    b98, b02, b17 = _cache("ug-gdp-b1998"), _cache("ug-gdp-b2002"), _cache("ug-gdp-b2017")
    assert round(100 * tva["1998"] / b98["1998"], 1) == 3.3 and round(100 * tva["2008"] / b02["2008"], 1) == 4.5
    assert round(100 * paye["1998"] / b98["1998"], 1) == 0.6 and round(100 * paye["2008"] / b02["2008"], 1) == 1.8
    assert round(100 * tva["2009"] / b02["2009"] if "2009" in b02 else 100 * tva["2009"] / 30101, 1) == 4.2
    assert round(100 * paye["2009"] / 30101, 1) == 1.8 and round(100 * (b17["2009"] / 30101 - 1)) == 60
    vat = _texte("vat", "_vat.qmd")
    assert "48,102 against 30,101" in vat


def test_remboursements_tva_du_texte():
    """Écart des remboursements TVA RSA / UBOS A.66 et ligne « tax refunds » (6200) cités au chapitre (27/12)."""
    vr, tr = _cache("ug-vat-refunds-rsa"), _cache("ug-tax-refunds-rsa")
    ubos = {"2021": -386.9, "2022": -440.2, "2023": -514.7, "2024": -637.3, "2025": -723.4}  # A.66, ligne Tax refunds
    ans = ["2021", "2022", "2023", "2024", "2025"]
    assert round(min(-tr[a] for a in ans)) == 77 and round(max(-tr[a] for a in ans)) == 99
    ecarts = {a: abs(ubos[a] - (vr[a] + tr[a])) for a in ans}
    assert all(ecarts[a] < 11 for a in ("2021", "2022", "2025")) and all(10 < ecarts[a] < 28 for a in ("2023", "2024"))
    assert round(min(vr[a] - ubos[a] for a in ans)) == 71 and round(max(vr[a] - ubos[a] for a in ans)) == 111


def test_montants_nssf_scg_du_texte():
    """Montants NSSF et SCG cités dans les chapitres (Q149 a, 27/12) : ceux du cache."""
    n, s = _cache("ug-nssf-contributions"), _cache("ug-scg-paid")
    b17, b24 = _cache("ug-gdp-b2017"), _cache("ug-gdp-b2024")
    assert (n["2012"], n["2025"]) == (472.9, 2127.8)
    assert round(100 * n["2012"] / b17["2012"], 1) == 0.7
    assert all(round(100 * n[a] / b17[a], 1) == 0.9 for a in ("2018", "2019", "2020", "2021"))
    assert all(round(100 * n[a] / b24[a], 1) == 0.8 for a in ("2021", "2022", "2023", "2024", "2025"))
    assert (s["2022"], s["2023"], s["2024"]) == (103.1, 102.1, 101.3)
    assert [round(100 * s[a] / b24[a], 2) for a in ("2022", "2023", "2024")] == [0.05, 0.05, 0.04]
    pen = _texte("pension-contributions", "_pensions.qmd")
    scg = _texte("senior-citizens-grant", "_senior_citizens_grant.qmd")
    assert "2,127.8 billion" in pen and "{{< include _gen/pen-amounts-rendement.md >}}" in pen
    assert "101.3 billion in 2023/24" in scg and "{{< include _gen/scg-amounts-rendement.md >}}" in scg


def test_prestations_nssf_du_texte():
    """Prestations NSSF citées au chapitre (27/12 soir) : celles du cache ; rupture de 2021/22."""
    b = _cache("ug-nssf-benefits")
    assert (b["2012"], b["2021"], b["2022"], b["2025"]) == (101.4, 642.3, 1189.5, 1322.6)
    pen = _texte("pension-contributions", "_pensions.qmd")
    for t in ("101.4 billion", "1,322.6 billion", "from 642.3 to 1,189.5 billion", "436.1 billion"):
        assert t in pen


def test_budget_scg_du_texte():
    """Budget approuvé SAGE + ESP (GUI-41, Q248 b) : montants du texte = cache ; écart au payé 18-20 Md."""
    b, s = _cache("ug-scg-budget"), _cache("ug-scg-paid")
    assert (b["2020"], b["2021"], b["2025"], b["2026"]) == (62.9, 62.9, 100.2, 121.2)
    assert all(round(b[a]) == 121 for a in ("2022", "2023", "2024"))
    assert all(18 <= b[a] - s[a] <= 20 for a in ("2022", "2023", "2024"))
    scg = _texte("senior-citizens-grant", "_senior_citizens_grant.qmd")
    assert "{{< include _gen/scg-budget.md >}}" in scg and "18 to 20 billion" in scg


def test_depense_sage_ancienne_du_texte():
    """Dépense État du SAGE 2011/12-2020/21 (Q263 a) : montants du texte = cache, deux périmètres sans recouvrement."""
    p, d = _cache("ug-scg-paid-sage-project"), _cache("ug-scg-paid-disability-elderly")
    assert sorted(p) == [str(a) for a in range(2012, 2018)] and sorted(d) == [str(a) for a in range(2018, 2022)]
    scg = _texte("senior-citizens-grant", "_senior_citizens_grant.qmd")
    assert "{{< include _gen/scg-paid-legacy.md >}}" in scg
    for a, v in {**p, **d}.items():
        if a not in ("2012", "2013"):
            assert f"{v:.2f} billion" in scg, (a, v)


def test_rendement_accises_du_texte():
    """Rendement des accises (Q443 b, 31/12) : montants, parts et recoupement UBOS A.66 cités au chapitre."""
    exc, pet, rf = _cache("ug-excise-rsa"), _cache("ug-petroleum-duty-rsa"), _cache("ug-tax-revenue-rsa")
    autres, casino = _cache("ug-other-goods-taxes-rsa"), _cache("ug-casino-tax-rsa")
    assert (exc["2025"], pet["2025"]) == (1883.1, 3801.0)
    assert round(exc["2025"] + pet["2025"], 1) == 5684.1
    assert round(100 * (exc["2025"] + pet["2025"]) / rf["2025"], 1) == 19.2
    assert round(100 * pet["1992"] / rf["1992"], 1) == 30.2 and round(100 * exc["1998"] / rf["1998"], 1) == 14.4
    # A.66 : ligne Petroleum, et excises hors pétrole (Other imports + Local goods)
    petrole = {"2021": 2453.4, "2022": 2686.3, "2023": 2825.2, "2024": 3205.2, "2025": 3801.0}
    hors = {"2021": 185.3 + 1480.0, "2025": 263.7 + 2429.7}
    assert all(pet[a] == v for a, v in petrole.items())
    assert round(autres["2021"] - casino["2021"], 1) == 319.5 and round(autres["2025"] - casino["2025"], 1) == 576.0
    reste = {a: round(hors[a] - exc[a] - autres[a] + casino[a], 1) for a in hors}
    assert reste == {"2021": 109.9, "2025": 234.3}
    txt = _texte("excise", "_excise.qmd")
    for bout in ("3,801.0\nbillion shillings", "5,684.1 billion shillings", "1,665.3 against 1,235.9",
                 "2,693.4 against 1,883.1", "319.5 billion shillings", "{{< include _gen/exc-yield-rendement.md >}}"):
        assert bout in txt, bout
