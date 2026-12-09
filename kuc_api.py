"""kuc_api.py -- l'API Python de la bibliotheque KuC (v2.6).

# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
    import kuc_api
    kuc_api.add([1, 2, 3], [10, 20, 30])        # -> [11, 22, 33]
    kuc_api.somme([1.5, 2.5])                   # -> 4.0
    kuc_api.matmul(a, b, n, m, p)               # matrices a plat, ligne par ligne

Tout passe par les kernels de la bibliotheque (IMPORT vecteurs / matrices /
reductions / histogrammes), executes en C si gcc existe, sinon par l'emulateur.
Tous les entiers  -> version INT ; sinon tout est converti en FLOAT.
"""
import kuc as mc

__all__ = ['add', 'sub', 'mul', 'scale', 'saxpy', 'somme', 'minimum', 'maximum',
           'produit_scalaire', 'matmul', 'transposer', 'histogramme', 'info']

BLOC = 256


class ErreurKucAPI(ValueError):
    pass


ErreurKudaAPI = ErreurKucAPI      # ancien nom (avant v2.22)


def _est_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _est_nombre(x):
    return _est_int(x) or isinstance(x, float)


def _verifier(nom, v):
    if not isinstance(v, (list, tuple)):
        raise ErreurKucAPI(f"{nom} doit etre une liste")
    for x in v:
        if not _est_nombre(x):
            raise ErreurKucAPI(f"{nom} : '{x!r}' n'est pas un nombre")
    return list(v)


def _suffixe(*valeurs):
    """'i' si tout est entier, sinon 'f' (et les listes sont converties)."""
    tout_int = all(_est_int(x) for v in valeurs for x in (v if isinstance(v, list) else [v]))
    return 'i' if tout_int else 'f'


def _conv(v, suf):
    if isinstance(v, list):
        return [x if suf == 'i' else float(x) for x in v]
    return v if suf == 'i' else float(v)


def _lit(x):
    if isinstance(x, float):
        if x != x or x in (float('inf'), float('-inf')):
            raise ErreurKucAPI("NaN et infini ne sont pas acceptes en entree")
        return repr(x)
    return str(x)


def _liste(v):
    return "[" + ", ".join(_lit(x) for x in v) + "]"


def _executer(modules, lignes, c=None):
    src = "".join(f"IMPORT {m}\n" for m in modules) + "\n".join(lignes) + "\n"
    sortie = []
    mode_c = mc.Interprete()._compilateur() is not None if c is None else c
    try:
        mc.executer(src, sortie.append, courses=not mode_c, mode_c=mode_c)
    except mc.ErreurKuc as e:
        raise ErreurKucAPI(str(e)) from None
    return [l for l in sortie if isinstance(l, list)]


def _zeros(nom, n, suf):
    return f"{nom} = ZEROS({n})" if suf == 'i' else f"{nom} = FZEROS({n})"


def _grille1(n):
    return (n + BLOC - 1) // BLOC


def _vec2(op, a, b):
    a, b = _verifier('a', a), _verifier('b', b)
    if len(a) != len(b):
        raise ErreurKucAPI(f"a et b n'ont pas la meme taille ({len(a)} et {len(b)})")
    if not a:
        return []
    s = _suffixe(a, b)
    a, b = _conv(a, s), _conv(b, s)
    n = len(a)
    return _executer(['vecteurs'], [
        f"a = {_liste(a)}", f"b = {_liste(b)}", _init_sortie('c', a, s),
        f"LAUNCH {op}_{s} <<<{_grille1(n)}, {BLOC}>>> (a, b, c, {n})", "PRINT c"])[0]


def _init_sortie(nom, modele, s):
    # tableau de meme taille que modele, du bon type (une copie suffit : tout est ecrase)
    return f"{nom} = {_liste(modele)}"


def add(a, b): return _vec2('add', a, b)
def sub(a, b): return _vec2('sub', a, b)
def mul(a, b): return _vec2('mul', a, b)


def scale(a, s):
    a = _verifier('a', a)
    if not _est_nombre(s):
        raise ErreurKucAPI("s doit etre un nombre")
    if not a:
        return []
    suf = _suffixe(a, s)
    a, s = _conv(a, suf), _conv(s, suf)
    n = len(a)
    return _executer(['vecteurs'], [
        f"a = {_liste(a)}", _init_sortie('c', a, suf),
        f"LAUNCH scale_{suf} <<<{_grille1(n)}, {BLOC}>>> (a, c, {_lit(s)}, {n})", "PRINT c"])[0]


def saxpy(alpha, x, y):
    x, y = _verifier('x', x), _verifier('y', y)
    if not _est_nombre(alpha):
        raise ErreurKucAPI("alpha doit etre un nombre")
    if len(x) != len(y):
        raise ErreurKucAPI(f"x et y n'ont pas la meme taille ({len(x)} et {len(y)})")
    if not x:
        return []
    suf = _suffixe(x, y, alpha)
    x, y, alpha = _conv(x, suf), _conv(y, suf), _conv(alpha, suf)
    n = len(x)
    return _executer(['vecteurs'], [
        f"x = {_liste(x)}", f"y = {_liste(y)}",
        f"LAUNCH saxpy_{suf} <<<{_grille1(n)}, {BLOC}>>> ({_lit(alpha)}, x, y, {n})", "PRINT y"])[0]


def _reduire(op, v, combiner):
    v = _verifier('v', v)
    if not v:
        raise ErreurKucAPI("liste vide")
    s = _suffixe(v)
    v = _conv(v, s)
    n = len(v)
    g = _grille1(n)
    partiel = [0] * g if s == 'i' else [0.0] * g
    p = _executer(['reductions'], [
        f"v = {_liste(v)}", f"p = {_liste(partiel)}",
        f"LAUNCH {op}_blocs_{s} <<<{g}, {BLOC}>>> (v, p, {n})", "PRINT p"])[0]
    r = combiner(p)
    if s == 'i' and not -2**63 <= r < 2**63:
        raise ErreurKucAPI("depassement : la somme sort de 64 bits")
    return r


def somme(v): return _reduire('somme', v, sum)
def minimum(v): return _reduire('min', v, min)
def maximum(v): return _reduire('max', v, max)


def produit_scalaire(a, b):
    return somme(mul(a, b)) if len(a) == len(b) and a else \
        _raise_taille(a, b)


def _raise_taille(a, b):
    if len(a) != len(b):
        raise ErreurKucAPI(f"a et b n'ont pas la meme taille ({len(a)} et {len(b)})")
    raise ErreurKucAPI("listes vides")


def _dim(nom, x):
    if not _est_int(x) or x <= 0:
        raise ErreurKucAPI(f"{nom} doit etre un entier > 0")


def matmul(a, b, n, m, p):
    """c (n x p) = a (n x m) * b (m x p), tableaux a plat, ligne par ligne."""
    for nom, x in (('n', n), ('m', m), ('p', p)):
        _dim(nom, x)
    a, b = _verifier('a', a), _verifier('b', b)
    if len(a) != n * m or len(b) != m * p:
        raise ErreurKucAPI(f"tailles incoherentes : a doit avoir {n * m} valeurs, b {m * p}")
    s = _suffixe(a, b)
    a, b = _conv(a, s), _conv(b, s)
    c0 = [0] * (n * p) if s == 'i' else [0.0] * (n * p)
    return _executer(['matrices'], [
        f"a = {_liste(a)}", f"b = {_liste(b)}", f"c = {_liste(c0)}",
        f"LAUNCH matmul_{s} <<<(({p} + 15) / 16, ({n} + 15) / 16), (16, 16)>>> (a, b, c, {n}, {m}, {p})",
        "PRINT c"])[0]


def transposer(a, lignes, colonnes):
    _dim('lignes', lignes)
    _dim('colonnes', colonnes)
    a = _verifier('a', a)
    if len(a) != lignes * colonnes:
        raise ErreurKucAPI(f"a doit avoir {lignes * colonnes} valeurs")
    s = _suffixe(a)
    a = _conv(a, s)
    return _executer(['matrices'], [
        f"a = {_liste(a)}", f"b = {_liste(a)}",
        f"LAUNCH transpose_{s} <<<(({colonnes} + 15) / 16, ({lignes} + 15) / 16), (16, 16)>>> "
        f"(a, b, {lignes}, {colonnes})", "PRINT b"])[0]


def histogramme(valeurs, nb):
    _dim('nb', nb)
    valeurs = _verifier('valeurs', valeurs)
    if not all(_est_int(x) for x in valeurs):
        raise ErreurKucAPI("histogramme : valeurs entieres seulement")
    if not valeurs:
        return [0] * nb
    n = len(valeurs)
    return _executer(['histogrammes'], [
        f"v = {_liste(valeurs)}", f"h = {_liste([0] * nb)}",
        f"LAUNCH histogramme_i <<<{_grille1(n)}, {BLOC}>>> (v, h, {n}, {nb})", "PRINT h"])[0]


def info():
    """Dictionnaire : version, moteur (C ou emulateur), modules, kernels et FUNC disponibles."""
    kernels, fonctions = {}, {}
    for nom, src in mc.BIBLIOTHEQUE.items():
        prog = mc.Parser(mc.lexer(src)).programme()
        kernels[nom] = [n[1] for n in prog if n[0] == 'kernel']
        fonctions[nom] = [n[1] for n in prog if n[0] == 'func']
    return {'version': mc.VERSION, 'moteur': 'C' if mc.Interprete()._compilateur() else 'emulateur',
            'modules': kernels, 'fonctions': fonctions}


if __name__ == '__main__':
    import json
    print(json.dumps(info(), indent=1))
