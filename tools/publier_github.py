#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
publier_github.py -- envoie le depot KuC sur GitHub depuis un telephone (Python standard seulement).

Le site GitHub ne sait pas envoyer des dossiers depuis un telephone : cet outil le fait par l'API.

  python tools/publier_github.py kuc-lang/kuc                 A BLANC : liste ce qui serait envoye, n'envoie rien
  python tools/publier_github.py kuc-lang/kuc --envoyer       envoie pour de vrai (demande le jeton)

A lancer depuis le depot dezippe (le dossier qui contient kuc.py, tests/, tools/, LICENSE).
Le jeton (il commence par « gh » puis « p_ ») est demande au clavier ou lu dans la variable GITHUB_TOKEN ; il n'est ni affiche
ni ecrit nulle part.

Garde-fous : l'outil REFUSE d'envoyer si un fichier contient un mot interdit (voir MOTS_INTERDITS),
un jeton, ou si un fichier historique est present (DM_*, anciens noms, anciennes versions).
"""
import base64
import fnmatch
import getpass
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"
BRANCHE = "main"

# Ces mots ne doivent jamais apparaitre dans le depot public (noms prives, jetons).
# (codes en base64 pour que ce fichier ne contienne pas lui-meme ces mots)
_CODES = ('QWxhaW4gTWF0aXA=', 'Qm9yZWxsZQ==', 'QWZyaUxpbms=', 'R0FSQU0=')
MOTS_INTERDITS = tuple(base64.b64decode(c).decode("utf-8") for c in _CODES) + ("gh" + "p_", "github" + "_pat_")

IGNORES_DOSSIERS = {"__pycache__", ".git", "opencl", "docs/historique"}
IGNORES_MOTIFS = ("*.pyc", "*.o", "*.so", "a.out", "DM_*", "*_v2[0-9]*", "*_v1[0-9]*", "*_v2[0-9][0-9]*",
                  "mini_cuda*", "kuda*", "*.kuda", "kuc-depot-*.zip", "*.zip", ".DS_Store")
ATTENDUS = ("kuc.py", "LICENSE", "NOTICE", "README.md", "CONTRIBUTING.md", "DCO", "tests/test_kuc.py")


class ErreurPublication(Exception):
    pass


def racine_du_depot():
    ici = os.path.dirname(os.path.abspath(__file__))
    for r in (os.path.dirname(ici), ici):
        if os.path.exists(os.path.join(r, "kuc.py")) and os.path.isdir(os.path.join(r, "tests")):
            return r
    raise ErreurPublication("Je ne trouve pas kuc.py et tests/ : lance cet outil depuis le depot dezippe "
                            "(python tools/publier_github.py ...).")


def lister(racine):
    """Chemins relatifs (avec /) des fichiers a envoyer, tries."""
    sortie = []
    for dossier, sous, fichiers in os.walk(racine):
        rel = os.path.relpath(dossier, racine).replace(os.sep, "/")
        rel = "" if rel == "." else rel
        sous[:] = [d for d in sous if d not in IGNORES_DOSSIERS and (rel + "/" + d).lstrip("/") not in IGNORES_DOSSIERS]
        for f in fichiers:
            if any(fnmatch.fnmatch(f, m) for m in IGNORES_MOTIFS):
                continue
            sortie.append((rel + "/" + f).lstrip("/"))
    return sorted(sortie)


def verifier(racine, fichiers):
    """Liste de problemes (vide = on peut envoyer)."""
    problemes = []
    for a in ATTENDUS:
        if a not in fichiers:
            problemes.append("fichier attendu absent : " + a)
    for f in fichiers:
        with open(os.path.join(racine, f), "rb") as h:
            donnees = h.read()
        try:
            texte = donnees.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for mot in MOTS_INTERDITS:
            if mot in texte:
                problemes.append("mot interdit « %s » dans %s" % (mot, f))
    return problemes


# ---------------------------------------------------------------- API GitHub
def appel(methode, chemin, jeton, corps=None):
    """Appel a l'API ; renvoie (code, json). Fonction isolee pour pouvoir etre remplacee dans les tests."""
    donnees = None if corps is None else json.dumps(corps).encode("utf-8")
    req = urllib.request.Request(API + chemin, data=donnees, method=methode)
    req.add_header("Authorization", "Bearer " + jeton)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "kuc-publier")
    if donnees is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            texte = r.read().decode("utf-8")
            return r.status, (json.loads(texte) if texte else {})
    except urllib.error.HTTPError as e:
        texte = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(texte)
        except ValueError:
            return e.code, {"message": texte[:200]}
    except urllib.error.URLError as e:
        raise ErreurPublication("Pas de connexion a GitHub : %s" % e.reason)


def exiger(code, rep, ok, quoi):
    if code not in ok:
        msg = rep.get("message", "") if isinstance(rep, dict) else str(rep)
        aide = ""
        if code == 401:
            aide = " (jeton refuse ou expire : recree-le)"
        elif code == 403:
            aide = " (le jeton n'a pas le droit `repo`, ou l'organisation doit l'approuver)"
        elif code == 404:
            aide = " (depot introuvable, ou jeton sans acces a ce depot)"
        raise ErreurPublication("%s : GitHub repond %s « %s »%s" % (quoi, code, msg, aide))
    return rep


def envoyer(racine, fichiers, depot, jeton, message, appeler=appel):
    """Cree les commits. Renvoie l'adresse du dernier commit."""
    code, moi = appeler("GET", "/user", jeton)
    moi = exiger(code, moi, (200,), "Lecture du compte")
    identite = {"name": moi.get("name") or "Michel F. NGUINDJEL",
                "email": "%s+%s@users.noreply.github.com" % (moi["id"], moi["login"])}
    signature = "\n\nSigned-off-by: %s <%s>" % (identite["name"], identite["email"])

    code, info = appeler("GET", "/repos/" + depot, jeton)
    info = exiger(code, info, (200,), "Lecture du depot " + depot)
    if not info.get("permissions", {}).get("push", True):
        raise ErreurPublication("Ce jeton n'a pas le droit d'ecrire dans " + depot)

    code, tete = appeler("GET", "/repos/%s/git/ref/heads/%s" % (depot, BRANCHE), jeton)
    parent = None
    base_tree = None
    if code == 200:
        parent = tete["object"]["sha"]
        code, c = appeler("GET", "/repos/%s/git/commits/%s" % (depot, parent), jeton)
        base_tree = exiger(code, c, (200,), "Lecture du dernier commit")["tree"]["sha"]
    else:
        # depot vide : l'API des « blobs » refuse tant qu'il n'y a aucun commit. On commence par la licence.
        with open(os.path.join(racine, "LICENSE"), "rb") as h:
            licence = h.read()
        code, rep = appeler("PUT", "/repos/%s/contents/LICENSE" % depot, jeton, {
            "message": "Ajoute la licence Apache-2.0" + signature, "branch": BRANCHE,
            "content": base64.b64encode(licence).decode("ascii"),
            "author": identite, "committer": identite})
        exiger(code, rep, (200, 201), "Premier commit (licence)")
        parent = rep["commit"]["sha"]
        base_tree = rep["commit"]["tree"]["sha"]

    entrees = []
    for i, f in enumerate(fichiers, 1):
        with open(os.path.join(racine, f), "rb") as h:
            donnees = h.read()
        code, rep = appeler("POST", "/repos/%s/git/blobs" % depot, jeton,
                            {"content": base64.b64encode(donnees).decode("ascii"), "encoding": "base64"})
        exiger(code, rep, (201,), "Envoi de " + f)
        entrees.append({"path": f, "mode": "100644", "type": "blob", "sha": rep["sha"]})
        print("  [%d/%d] %s" % (i, len(fichiers), f))
    code, arbre = appeler("POST", "/repos/%s/git/trees" % depot, jeton, {"base_tree": base_tree, "tree": entrees})
    arbre = exiger(code, arbre, (201,), "Creation de l'arbre")
    code, commit = appeler("POST", "/repos/%s/git/commits" % depot, jeton, {
        "message": message + signature, "tree": arbre["sha"], "parents": [parent],
        "author": identite, "committer": identite})
    commit = exiger(code, commit, (201,), "Creation du commit")
    code, rep = appeler("PATCH", "/repos/%s/git/refs/heads/%s" % (depot, BRANCHE), jeton, {"sha": commit["sha"]})
    exiger(code, rep, (200,), "Mise a jour de la branche " + BRANCHE)
    return "https://github.com/%s/commit/%s" % (depot, commit["sha"])


def version_de(racine):
    try:
        with open(os.path.join(racine, "kuc.py"), encoding="utf-8") as h:
            for ligne in h:
                if ligne.startswith("VERSION = "):
                    return ligne.split("=", 1)[1].strip().strip("\"'")
    except OSError:
        pass
    return "?"


def principal(argv, lire_jeton=None, appeler=appel):
    args = [a for a in argv[1:] if not a.startswith("--")]
    pour_de_vrai = "--envoyer" in argv
    if len(args) != 1 or "/" not in args[0]:
        print("Usage : python tools/publier_github.py proprietaire/depot [--envoyer]\n"
              "Exemple : python tools/publier_github.py kuc-lang/kuc")
        return 2
    depot = args[0]
    try:
        racine = racine_du_depot()
        fichiers = lister(racine)
        print("Depot : %s   (%d fichiers, KuC v%s)" % (depot, len(fichiers), version_de(racine)))
        problemes = verifier(racine, fichiers)
        if problemes:
            print("\nJE N'ENVOIE RIEN : problemes a corriger d'abord :")
            for p in problemes:
                print("  - " + p)
            return 1
        for f in fichiers:
            print("  " + f)
        if not pour_de_vrai:
            print("\nA BLANC : rien n'a ete envoye. Pour envoyer pour de vrai, ajoute --envoyer.")
            return 0
        jeton = (lire_jeton() if lire_jeton else
                 (os.environ.get("GITHUB_TOKEN") or getpass.getpass("Colle ton jeton (rien ne s'affiche) : "))).strip()
        if not jeton:
            raise ErreurPublication("Aucun jeton.")
        message = "KuC v%s" % version_de(racine)
        print("\nEnvoi vers https://github.com/%s ..." % depot)
        lien = envoyer(racine, fichiers, depot, jeton, message, appeler)
        print("\nTERMINE : %s\nPense a SUPPRIMER le jeton sur GitHub (Settings > Developer settings)." % lien)
        return 0
    except ErreurPublication as e:
        print("\nERREUR : %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(principal(sys.argv))
