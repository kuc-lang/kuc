#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Michel F. NGUINDJEL et les contributeurs de KuC
"""
fuzz_c.py -- test "differentiel" : le C genere donne-t-il EXACTEMENT ce que donne l'emulateur ?

Lancer :   python fuzz_c.py [nombre_de_programmes] [graine] [mode]      (defaut : 60 programmes, graine 1)
           mode 'sain' : programmes qui tournent sans erreur (compare de vrais calculs) ; 'limite', 'opencl', 'reel'...

Le script fabrique des kernels types ALEATOIRES (arithmetique, FLOAT, tableaux, IF, WHILE,
SHARED, SYNC, ATOMIC, erreurs...), les lance avec l'emulateur ET avec le C, et compare tout :
les valeurs finales (bit a bit pour les FLOAT) et, quand il y a une erreur, son texte, sa
ligne, sa colonne et le thread. S'il y a une difference, il affiche le programme et s'arrete.
"""
import os
import random
import re
import sys
import time

# marche a plat (tout dans le meme dossier) comme dans le depot (tools/, tests/ a cote de kuc.py)
_ICI = os.path.dirname(os.path.abspath(__file__))
_RACINE = _ICI if os.path.exists(os.path.join(_ICI, 'kuc.py')) else os.path.dirname(_ICI)
for _d in (os.path.join(_RACINE, 'tools'), _RACINE, _ICI):
    if os.path.isdir(_d) and _d not in sys.path:
        sys.path.insert(0, _d)
import kuc as mc

BIG = ['9223372036854775807', '4611686018427387904', '3037000500', '2147483648']
INF = '1' + '0' * 400 + '.0'
FLOATS = ['0.0', '1.5', '2.25', '0.1', '3.0', '7.75', '(-0.0)', f'({INF} - {INF})', INF]
FLT_MAX = '340282346638528859811704183484516925440.0'
F32S = ['0.0', '1.5', '0.1', '16777216.0', '(-0.0)', '3.0', FLT_MAX]
INTARR, FLTARR = ['a', 'b'], ['f', 'g']
SAIN = False         # mode 'sain' : pas d'infini, pas de tres grands entiers
STO_ENT = {'u': 'UINT8', 'k': 'INT32'}      # tableaux de stockage entier (valent INT en calcul)


# dans une FUNC : ni tableaux, ni parametres du kernel, ni threadIdx...
INTERDIT_FUNC = re.compile(r'\b(a|b|f|g|u|k|h|n|x|y|s1|s2|laneIdx|warpIdx|threadIdx|blockIdx|blockDim|gridDim|LEN)\b')


class Gen:
    mode_fn = False
    s2 = None          # SHARED 2D du kernel : (type, lignes, colonnes)

    def __init__(self, rnd):
        self.r = rnd
        self.fdefs, self.nvis = [], 0        # FUNC definies : (nom, types des parametres, type rendu)
        self.sûr = rnd.choice([0.3, 0.95, 0.98, 0.995])     # proba d'ecrire une expression "raisonnable"
        self.portees = [{}]
        self.nb_var = 0
        self.partages = []     # (nom, type)
        self.lignes = []
        self.ind = 1

    def vars(self, t):
        return [n for p in self.portees for n, ty in p.items() if ty == t]

    def idx(self, arr, d):
        n = f"LEN({arr})"
        if self.r.random() < self.sûr:
            return f"(ABS({self.ie(d - 1)}) % {n})" if self.r.random() < 0.8 else f"(threadIdx % {n})"
        return self.ie(d - 1)

    def i2(self, n, d):
        """un indice pour une dimension de taille n (parfois hors limites)"""
        if self.r.random() < self.sûr:
            return f"(ABS({self.ie(d - 1)}) % {n})"
        return self.ie(d - 1)

    def ie(self, d=3):
        if not self.mode_fn:
            return self._ie(d)
        for _ in range(40):
            e = self._ie(d)
            if not INTERDIT_FUNC.search(e):
                return e
        return {'INT': '3', 'FLOAT': '1.5', 'FLOAT32': 'FLOAT32(1.5)'}['INT']

    def _ie(self, d=3):
        r = self.r
        if d <= 0 or r.random() < 0.25:
            k = r.random()
            if k < 0.35:
                return str(r.choice([0, 1, 2, 3, 5, 7, 10, 100]))
            if k < 0.42:
                return r.choice(BIG)
            pool = self.vars('INT') + ['threadIdx', 'blockIdx', 'blockDim', 'gridDim', 'n'] + \
                   [f'{a}.{c}' for a in ('threadIdx', 'blockIdx', 'blockDim', 'gridDim') for c in 'xyz'] + \
                   ['laneIdx', 'warpIdx', 'warpSize']
            return r.choice(pool)
        if r.random() < 0.08:
            c = self.appel_fn('INT', d)
            if c:
                return c
        if r.random() < 0.07:                      # v2.26 : operateurs bit a bit
            q = r.random()
            if q < 0.45:
                return f"({self.ie(d - 1)} {r.choice(['&', '|', '^'])} {self.ie(d - 1)})"
            if q < 0.60:
                return f"(~{self.ie(d - 1)})"
            mod = r.choice([8, 40, 64, 70])
            cnt = f"(ABS({self.ie(d - 1)}) % {mod})" if r.random() < 0.9 else self.ie(d - 1)
            return f"({self.ie(d - 1)} {r.choice(['<<', '>>'])} {cnt})"
        k = r.random()
        if k < 0.30:
            op = r.choice(['+', '-', '*', '+', '-'])
            return f"({self.ie(d - 1)} {op} {self.ie(d - 1)})"
        if k < 0.38:
            den = f"(ABS({self.ie(d - 1)}) + 1)" if r.random() < self.sûr else self.ie(d - 1)
            return f"({self.ie(d - 1)} {r.choice(['/', '%'])} {den})"
        if k < 0.46:
            arr = r.choice(INTARR + [n for n, t in self.partages if t == 'INT'])
            return f"{arr}[{self.idx(arr, d)}]"
        if k < 0.50:
            arr = r.choice(list(STO_ENT) + [n for n, t in self.partages if t in STO_ENT.values()])
            return f"{arr}[{self.idx(arr, d)}]"
        if k < 0.51 and self.s2 and self.s2[0] in ('INT', 'UINT8', 'INT32') and not self.mode_fn:
            return f"s2[{self.i2(self.s2[1], d)}][{self.i2(self.s2[2], d)}]"
        if k < 0.52:
            return f"{r.choice(['INT32', 'UINT8'])}({self.ie(d - 1)})"
        if k < 0.55:
            return f"({self.ie(d - 1)} {r.choice(['==', '!=', '<', '>', '<=', '>='])} {self.ie(d - 1)})"
        if k < 0.60:
            return f"({self.fe(d - 1)} {r.choice(['<', '>', '==', '<=', '!='])} {self.ie(d - 1)})"
        if k < 0.66:
            return f"({self.ie(d - 1)} {r.choice(['AND', 'OR'])} {self.ie(d - 1)})"
        if k < 0.70:
            return f"(NOT {self.ie(d - 1)})"
        if k < 0.75:
            return f"(-{self.ie(d - 1)})"
        if k < 0.82:
            return f"{r.choice(['MIN', 'MAX'])}({self.ie(d - 1)}, {self.ie(d - 1)})"
        if k < 0.87:
            return f"ABS({self.ie(d - 1)})"
        if k < 0.93:
            return f"INT({self.fe(d - 1)})"
        return f"LEN({r.choice(INTARR + FLTARR)})"

    def fe(self, d=3):
        if not self.mode_fn:
            return self._fe(d)
        for _ in range(40):
            e = self._fe(d)
            if not INTERDIT_FUNC.search(e):
                return e
        return {'INT': '3', 'FLOAT': '1.5', 'FLOAT32': 'FLOAT32(1.5)'}['FLOAT']

    def _fe(self, d=3):
        r = self.r
        if d <= 0 or r.random() < 0.25:
            k = r.random()
            if k < 0.45:
                return r.choice(FLOATS if r.random() < 0.3 else FLOATS[:6])
            pool = self.vars('FLOAT') + ['x']
            return r.choice(pool)
        if r.random() < 0.08:
            c = self.appel_fn('FLOAT', d)
            if c:
                return c
        k = r.random()
        if k < 0.30:
            return f"({self.fe(d - 1)} {r.choice(['+', '-', '*'])} {self.fe(d - 1)})"
        if k < 0.38:
            den = f"(ABS({self.fe(d - 1)}) + 1.0)" if r.random() < self.sûr else self.fe(d - 1)
            return f"({self.fe(d - 1)} / {den})"
        if k < 0.50:
            arr = r.choice(FLTARR + [n for n, t in self.partages if t == 'FLOAT'])
            return f"{arr}[{self.idx(arr, d)}]"
        if k < 0.52:   # melange FLOAT32 / FLOAT : le resultat est un FLOAT
            return f"({self.he(d - 1)} {r.choice(['+', '-', '*', '/'])} {self.fe(d - 1)})"
        if k < 0.58:   # melange INT / FLOAT : conversion explicite inseree par le verificateur
            return f"({self.ie(d - 1)} {r.choice(['+', '-', '*', '/'])} {self.fe(d - 1)})"
        if k < 0.64:
            return f"(-{self.fe(d - 1)})"
        if k < 0.72:
            inner = f"ABS({self.fe(d - 1)})" if r.random() < self.sûr else self.fe(d - 1)
            return f"SQRT({inner})"
        if k < 0.80:
            return f"FLOAT({self.ie(d - 1)})"
        if k < 0.88:
            return f"{r.choice(['MIN', 'MAX'])}({self.fe(d - 1)}, {self.fe(d - 1)})"
        if k < 0.93:
            return f"{r.choice(['MIN', 'MAX'])}({self.ie(d - 1)}, {self.fe(d - 1)})"
        return f"ABS({self.fe(d - 1)})"

    def he(self, d=3):
        if not self.mode_fn:
            return self._he(d)
        for _ in range(40):
            e = self._he(d)
            if not INTERDIT_FUNC.search(e):
                return e
        return {'INT': '3', 'FLOAT': '1.5', 'FLOAT32': 'FLOAT32(1.5)'}['FLOAT32']

    def _he(self, d=3):
        """Expression FLOAT32 (calcul en simple precision)."""
        r = self.r
        if d <= 0 or r.random() < 0.25:
            k = r.random()
            if k < 0.35:
                return f"FLOAT32({r.choice(F32S)})"
            pool = self.vars('FLOAT32') + ['y']
            return r.choice(pool)
        if r.random() < 0.08:
            c = self.appel_fn('FLOAT32', d)
            if c:
                return c
        k = r.random()
        if k < 0.34:
            return f"({self.he(d - 1)} {r.choice(['+', '-', '*'])} {self.he(d - 1)})"
        if k < 0.42:
            den = f"(ABS({self.he(d - 1)}) + FLOAT32(1.0))" if r.random() < self.sûr else self.he(d - 1)
            return f"({self.he(d - 1)} / {den})"
        if k < 0.58:
            arr = r.choice(['h'] + [n for n, t in self.partages if t == 'FLOAT32'])
            return f"{arr}[{self.idx(arr, d)}]"
        if k < 0.66:
            return f"({self.ie(d - 1)} {r.choice(['+', '-', '*', '/'])} {self.he(d - 1)})"
        if k < 0.72:
            return f"(-{self.he(d - 1)})"
        if k < 0.80:
            inner = f"ABS({self.he(d - 1)})" if r.random() < self.sûr else self.he(d - 1)
            return f"SQRT({inner})"
        if k < 0.88:
            return f"{r.choice(['MIN', 'MAX'])}({self.he(d - 1)}, {self.he(d - 1)})"
        if k < 0.94:
            return f"FLOAT32({self.fe(d - 1)})"
        return f"ABS({self.he(d - 1)})"

    def appel_fn(self, ret, d):
        cands = [f for f in self.fdefs[:self.nvis] if f[2] == ret
                 and not (self.mode_fn and any(p.endswith('[]') for p in f[1]))]
        if not cands or d <= 0:
            return None
        nom, pts, _ = self.r.choice(cands)
        args = []
        for pt in pts:
            if pt.endswith('[]'):
                args.append(self.r.choice(self.tableaux(pt)))
                continue
            gen = self.ie if pt == 'INT' else self.r.choice([self.ie, self.fe, self.he])
            args.append(gen(d - 1))
        return f"{nom}({', '.join(args)})"

    def tableaux(self, pt):
        base = {'INT[]': ['a', 'b'], 'FLOAT[]': ['f', 'g'], 'INT32[]': ['k'], 'UINT8[]': ['u'],
                'FLOAT32[]': ['h']}[pt]
        return base + [n for n, t in self.partages if t + '[]' == pt]

    def expr_de(self, t, d=3):
        return {'INT': self.ie, 'FLOAT': self.fe, 'FLOAT32': self.he}[t](d)

    # ---- corps d'une FUNC ----
    def instr_fn(self, d):
        r = self.r
        k = r.random()
        if k < 0.55 or d <= 0:
            t = r.choice(['INT', 'FLOAT', 'FLOAT32'])
            existants = self.vars(t)
            expr = self.expr_de(t)
            if existants and r.random() < 0.5:
                nom = r.choice(existants)
            else:
                self.nb_var += 1
                nom = f"v{self.nb_var}"
                self.portees[-1][nom] = t
            self.emit(f"{nom} = {expr}")
        elif k < 0.8:
            self.emit(f"IF {self.ie(2)}")
            self.bloc_fn(r.randint(1, 2), d - 1)
            if r.random() < 0.5:
                self.emit("ELSE")
                self.bloc_fn(r.randint(1, 2), d - 1)
            self.emit("END")
        else:
            self.nb_var += 1
            c = f"w{self.nb_var}"
            self.emit(f"{c} = 0")
            self.emit(f"WHILE {c} < {r.randint(1, 5)}")
            self.bloc_fn(r.randint(1, 2), d - 1, ajouter=f"{c} = {c} + 1")
            self.emit("END")

    def bloc_fn(self, n, d, ajouter=None):
        self.portees.append({})
        self.ind += 1
        for _ in range(n):
            self.instr_fn(d)
        if ajouter:
            self.emit(ajouter)
        if self.r.random() < 0.4:
            self.emit(f"RETURN {self.expr_de(self.ret)}")
        self.ind -= 1
        self.portees.pop()

    def definir_tableau(self, i, rnd, visibles):
        """FUNC fn<i> qui LIT un tableau : somme de q[...] avec des indices parfois hors limites."""
        typ = rnd.choice(['INT', 'FLOAT', 'INT32', 'UINT8', 'FLOAT32'])
        calc = {'INT': 'INT', 'INT32': 'INT', 'UINT8': 'INT', 'FLOAT': 'FLOAT', 'FLOAT32': 'FLOAT32'}[typ]
        zero = {'INT': '0', 'FLOAT': '0.0', 'FLOAT32': 'FLOAT32(0.0)'}[calc]
        ret = rnd.choice({'INT': ['INT', 'FLOAT', 'FLOAT32'], 'FLOAT': ['FLOAT', 'FLOAT32'],
                          'FLOAT32': ['FLOAT32', 'FLOAT']}[calc])
        surs = rnd.random() < 0.9
        lignes = [f"FUNC {ret} fn{i}({typ}[] q, INT p)", f"    t = {zero}", "    c = 0",
                  f"    WHILE c < {rnd.randint(1, 4)}"]
        ix = rnd.choice(["(ABS(p + c) % LEN(q))", "(ABS(p) % LEN(q))"]) if surs else \
            rnd.choice(["p + c", "p - c", "LEN(q) + c - 1"])
        lignes += [f"        t = t + q[{ix}]", "        c = c + 1", "    END"]
        if rnd.random() < 0.3:
            lignes += [f"    IF t > {zero}", "        RETURN t", "    END", f"    RETURN {zero}"]
        else:
            lignes += ["    RETURN t"]
        visibles.append((f"fn{i}", [f"{typ}[]", 'INT'], ret))
        return "\n".join([*lignes[:1], *lignes[1:], "END", ""])

    def definir_fonction(self, i, rnd, sur, visibles):
        """Texte d'une FUNC fn<i> (peut appeler fn0..fn<i-1>)."""
        if rnd.random() < 0.3:
            return self.definir_tableau(i, rnd, visibles)
        params = [(f"p{j}", rnd.choice(['INT', 'FLOAT', 'FLOAT32'])) for j in range(rnd.randint(1, 3))]
        ret = rnd.choice(['INT', 'FLOAT', 'FLOAT32'])
        sub = Gen(rnd)
        sub.mode_fn, sub.sûr, sub.ret = True, sur, ret
        sub.fdefs, sub.nvis = visibles, i
        sub.portees = [{p: t for p, t in params}, {}]
        for _ in range(rnd.randint(0, 3)):
            sub.instr_fn(2)
        sub.emit(f"RETURN {sub.expr_de(ret)}")
        entete = f"FUNC {ret} fn{i}(" + ", ".join(f"{t} {p}" for p, t in params) + ")"
        visibles.append((f"fn{i}", [t for _p, t in params], ret))
        return "\n".join([entete, *sub.lignes, "END", ""])

    def emit(self, t):
        self.lignes.append('    ' * self.ind + t)

    def bloc(self, n, d, haut=False):
        self.portees.append({})
        self.ind += 1
        for _ in range(n):
            self.instr(d, haut)
        self.ind -= 1
        self.portees.pop()

    def instr(self, d, haut=False):
        r = self.r
        k = r.random()
        if (haut or self.unif) and r.random() < 0.10:   # fonction de warp (haut niveau, ou IF/WHILE ou tout le warp passe)
            op = r.choice(['WARP_SUM', 'WARP_MIN', 'WARP_MAX', 'WARP_ANY', 'WARP_ALL',
                           'WARP_BALLOT', 'WARP_SHFL', 'WARP_SHFL_DOWN', 'WARP_SHFL_UP',
                           'WARP_SHFL_XOR'])
            t = r.choice(['INT', 'FLOAT'])
            val = self.ie() if t == 'INT' else self.fe()
            arg = f"{val}, {r.choice(['0', '1', '2', '3', '31', '(-1)', '40', '1000', self.ie(1)])}" \
                if op in ('WARP_SHFL', 'WARP_SHFL_DOWN', 'WARP_SHFL_UP', 'WARP_SHFL_XOR') else val
            self.nb_var += 1
            nom = f"v{self.nb_var}"
            self.emit(f"{nom} = {op}({arg})")
            self.portees[-1][nom] = 'INT' if op in ('WARP_ANY', 'WARP_ALL', 'WARP_BALLOT') else t
            return
        if self.s2 and k < 0.07:
            t2, R, C = self.s2
            val = {'INT': lambda: self.ie(), 'FLOAT': lambda: self.fe(),
                   'UINT8': lambda: f"(ABS({self.ie()}) % 256)",
                   'INT32': lambda: f"(ABS({self.ie()}) % 65536)"}[t2]()
            self.emit(f"s2[{self.i2(R, 2)}][{self.i2(C, 2)}] = {val}")
        elif k < 0.30:
            t = r.choice(['INT', 'FLOAT', 'FLOAT32'])
            existants = self.vars(t)
            expr = self.ie() if t == 'INT' else (self.fe() if t == 'FLOAT' else self.he())
            if existants and r.random() < 0.5:
                nom = r.choice(existants)
            else:
                self.nb_var += 1
                nom = f"v{self.nb_var}"
                self.portees[-1][nom] = t
            self.emit(f"{nom} = {expr}")
        elif k < 0.55:
            q = r.random()
            if q < 0.18:
                arr = r.choice(list(STO_ENT) + [n for n, t in self.partages if t in STO_ENT.values()])
                modulo = 256 if (arr == 'u' or arr in dict(self.partages) and dict(self.partages)[arr] == 'UINT8') else 65536
                e = f"(ABS({self.ie()}) % {modulo})" if r.random() < self.sûr else self.ie()
                self.emit(f"{arr}[{self.idx(arr, 2)}] = {e}")
            elif q < 0.36:
                arr = r.choice(['h'] + [n for n, t in self.partages if t == 'FLOAT32'])
                src = r.choice([self.he, self.he, self.fe, self.ie])
                self.emit(f"{arr}[{self.idx(arr, 2)}] = {src()}")
            elif q < 0.65:
                arr = r.choice(INTARR + [n for n, t in self.partages if t == 'INT'])
                self.emit(f"{arr}[{self.idx(arr, 2)}] = {self.ie()}")
            else:
                arr = r.choice(FLTARR + [n for n, t in self.partages if t == 'FLOAT'])
                self.emit(f"{arr}[{self.idx(arr, 2)}] = {self.fe()}")
        elif k < 0.65:
            op = r.choice(['ADD', 'MIN', 'MAX'])
            if r.random() < 0.5:
                self.emit(f"ATOMIC_{op} {r.choice(INTARR)}[{self.idx('a', 2)}], {self.ie()}")
            else:
                self.emit(f"ATOMIC_{op} {r.choice(FLTARR)}[{self.idx('f', 2)}], {self.fe()}")
        elif k < 0.80 and d > 0:
            uni = r.random() < 0.25          # condition la meme pour tout un warp (W2)
            cond = r.choice(["warpIdx % 2 == 0", "warpIdx < 1", "warpIdx >= 1", "warpIdx != 1",
                             "warpIdx + 1 > 0"]) if uni else self.ie(2)
            ancien, self.unif = self.unif, self.unif and uni
            self.emit(f"IF {cond}")
            self.bloc(r.randint(1, 3), d - 1)
            if r.random() < 0.3:                   # v2.26 : ELSE IF (un seul END)
                self.emit(f"ELSE IF {self.ie(2)}")
                self.bloc(r.randint(1, 2), d - 1)
            if r.random() < 0.5:
                self.emit("ELSE")
                self.bloc(r.randint(1, 2), d - 1)
            self.emit("END")
            self.unif = ancien
        elif k < 0.88 and d > 0:
            self.nb_var += 1
            c = f"w{self.nb_var}"
            if r.random() < 0.4:                   # v2.26 : FOR
                self.emit(f"FOR {c} = {r.randint(0, 1)} UNTIL {r.randint(1, 4)}")
                self.bloc(r.randint(1, 3), d - 1)
                self.emit("END")
                return
            self.emit(f"{c} = 0")
            self.emit(f"WHILE {c} < {r.randint(1, 4)}")
            self.bloc(r.randint(1, 3), d - 1)
            self.ind += 1
            self.emit(f"{c} = {c} + 1")
            self.ind -= 1
            self.emit("END")
        elif k < 0.93 and self.phases_ok and (haut or r.random() < 0.5):
            self.emit("SYNC")
        else:
            self.emit(f"{r.choice(INTARR)}[{self.idx('a', 1)}] = {self.ie()}")

    def programme(self):
        r = self.r
        self.phases_ok = r.random() < 0.5
        self.unif = True
        corps = []
        self.lignes = []
        defs_fn = []
        self.fdefs = []
        for i in range(r.choice([0, 0, 1, 2, 3])):
            defs_fn.append(self.definir_fonction(i, r, self.sûr, self.fdefs))
        self.nvis = len(self.fdefs)
        if r.random() < 0.5:
            nom = 's1'
            t = r.choice(['INT', 'FLOAT', 'INT32', 'UINT8', 'FLOAT32'])
            taille = r.choice([4, 8])
            self.emit(f"SHARED {t} {nom}[{taille}]")
            self.partages.append((nom, t))
        self.s2 = None
        if r.random() < 0.4:
            t2 = r.choice(['INT', 'FLOAT', 'UINT8', 'INT32'])
            R, C = r.choice([(2, 3), (3, 4), (4, 2), (1, 5)])
            self.emit(f"SHARED {t2} s2[{R}][{C}]")
            self.s2 = (t2, R, C)
        # le bloc de haut niveau partage la portee du kernel : on ouvre une portee
        for _ in range(r.randint(3, 9)):
            self.instr(2, haut=True)
        G, B = r.choice([1, 2, 3]), r.choice([1, 4, 5, 8, 40])
        if r.random() < 0.4:          # grille / bloc 2D ou 3D
            G = r.choice(["(2, 2)", "(3, 1, 2)", "(1, 3)", "2"])
            B = r.choice(["(2, 2)", "(4, 2)", "(2, 2, 2)", "(3, 1, 2)", "6"])
        N = r.choice([3, 8, 13])
        gros = [] if SAIN else [9223372036854775807, -9223372036854775808, 4611686018427387904]
        ints = [r.choice([0, 1, 2, -3, 7, 100, -100] + gros) if r.random() < 0.3 else r.randint(-9, 9)
                for _ in range(N)]
        flts = [r.choice(FLOATS[:6] + ['(0.0 - 0.0)', '(-0.0)'] + ([] if SAIN else [f'({INF} - {INF})', INF])) if r.random() < 0.4 else f"{r.randint(-50, 50) / 4}"
                for _ in range(N)]
        ints2 = [str(r.randint(-5, 20)) for _ in range(N)]
        flts2 = [f"{r.randint(-9, 9) / 2}" for _ in range(N)]
        us = [str(r.choice([0, 1, 127, 128, 254, 255]) if r.random() < 0.3 else r.randint(0, 255))
              for _ in range(N)]
        ks = [r.choice((['0', '65536', '(-1)'] if SAIN else ['2147483647', '(-2147483647 - 1)', '0', '65536', '(-1)'])) if r.random() < 0.3
              else str(r.randint(-9, 9)) for _ in range(N)]
        hs = [r.choice(F32S + ([] if SAIN else ['0.30000000000000004', '(-16777217.0)', f'({INF} - {INF})', INF]))
              if r.random() < 0.4 else f"{r.randint(-50, 50) / 4}" for _ in range(N)]
        ent = lambda v: ('(-9223372036854775807 - 1)' if v == -9223372036854775808 else (f"({v})" if v < 0 else str(v)))
        src = [*defs_fn, "KERNEL k(INT[] a, INT[] b, FLOAT[] f, FLOAT[] g, UINT8[] u, INT32[] k, FLOAT32[] h, INT n, FLOAT x, FLOAT32 y)", *self.lignes, "END", "",
               f"a = [{', '.join(ent(v) for v in ints)}]",
               f"b = [{', '.join(ints2)}]",
               f"f = [{', '.join(flts)}]",
               f"g = [{', '.join(flts2)}]",
               f"u = [{', '.join(us)}]",
               f"k = [{', '.join(ks)}]",
               f"h = [{', '.join(hs)}]",
               f"LAUNCH k <<<{G}, {B}>>> (a, b, f, g, u, k, h, {r.randint(0, N)}, "
               f"{r.choice(['2.5', '0.5', '3'])}, {r.choice(['0.1', '1.5', '3'])})",
               "PRINT a", "PRINT b", "PRINT f", "PRINT g", "PRINT u", "PRINT k", "PRINT h"]
        return "\n".join(src)


class GenLimite:
    """v2.28 : programmes pour un APPAREIL LIMITE (GPU de telephone : pas de FLOAT double, pas
    d'ATOMIC 64 bits). Seulement INT (64 bits), INT32, UINT8, FLOAT32 et ATOMIC sur INT32.
    Sans course par construction : chaque thread n'ecrit que sa propre case ; les tableaux lus
    ne sont jamais ecrits ; le tableau d'atomiques n'est touche que par des ATOMIC."""
    N = 24

    def __init__(self, rnd):
        self.r = rnd
        self.lignes = []
        self.ind = 1
        self.portees = [['gid']]
        self.nb = 0

    def emit(self, t):
        self.lignes.append("    " * self.ind + t)

    def vars(self):
        return [v for p in self.portees for v in p]

    def idx(self, d):
        return f"(ABS({self.ie(d - 1)}) % {self.N})"

    def ie(self, d=3):
        r = self.r
        if d <= 0 or r.random() < 0.25:
            k = r.random()
            if k < 0.35:
                return str(r.choice([0, 1, 2, 3, 5, 7, 10, 255, 1000, 65535]))
            if k < 0.45:
                return "threadIdx.x"
            return r.choice(self.vars())
        k = r.random()
        if k < 0.30:
            return f"({self.ie(d - 1)} {r.choice(['+', '-', '*'])} {self.ie(d - 1)})"
        if k < 0.36:
            return f"({self.ie(d - 1)} {r.choice(['/', '%'])} (ABS({self.ie(d - 1)}) + 1))"
        if k < 0.46:
            return f"{r.choice(['a', 'w', 'u'])}[{self.idx(d)}]"
        if k < 0.58:
            return f"({self.ie(d - 1)} {r.choice(['&', '|', '^'])} {self.ie(d - 1)})"
        if k < 0.64:
            return f"(~{self.ie(d - 1)})"
        if k < 0.70:
            return f"({self.ie(d - 1)} {r.choice(['<<', '>>'])} (ABS({self.ie(d - 1)}) % 20))"
        if k < 0.78:
            return f"{r.choice(['MIN', 'MAX'])}({self.ie(d - 1)}, {self.ie(d - 1)})"
        if k < 0.84:
            return f"ABS({self.ie(d - 1)})"
        if k < 0.90:
            return f"({self.ie(d - 1)} {r.choice(['==', '!=', '<', '>', '<=', '>='])} {self.ie(d - 1)})"
        if k < 0.95:
            return f"INT32({self.ie(d - 1)} % 100000)"
        return f"({self.ie(d - 1)} {r.choice(['AND', 'OR'])} {self.ie(d - 1)})"

    def fe(self, d=3):
        r = self.r
        if d <= 0 or r.random() < 0.3:
            k = r.random()
            if k < 0.4:
                return f"FLOAT32({r.choice(['0.5', '1.5', '2.25', '0.1', '3.0', '0.3333'])})"
            return f"h[{self.idx(d)}]"
        k = r.random()
        if k < 0.45:
            return f"({self.fe(d - 1)} {r.choice(['+', '-', '*'])} {self.fe(d - 1)})"
        if k < 0.60:
            return f"FLOAT32({self.ie(d - 1)} % 1000)"
        if k < 0.75:
            return f"{r.choice(['MIN', 'MAX'])}({self.fe(d - 1)}, {self.fe(d - 1)})"
        if k < 0.85:
            return f"ABS({self.fe(d - 1)})"
        if k < 0.93:
            return f"(-{self.fe(d - 1)})"
        return f"({self.fe(d - 1)} / (ABS({self.fe(d - 1)}) + FLOAT32(1.0)))"

    def bloc(self, n, d):
        for _ in range(n):
            self.instr(d)

    def instr(self, d):
        r = self.r
        k = r.random()
        if k < 0.22:
            self.nb += 1
            nom = f"v{self.nb}"
            self.emit(f"{nom} = {self.ie()}")
            self.portees[-1].append(nom)
        elif k < 0.40:
            self.emit(f"o[gid] = {self.ie()}")
        elif k < 0.50:
            self.emit(f"q[gid] = {self.fe()}")
        elif k < 0.58:
            self.emit(f"s8[gid] = ABS({self.ie()}) % 256")
        elif k < 0.66:
            self.emit(f"s32[gid] = {self.ie()} % 100000")
        elif k < 0.80:
            self.emit(f"ATOMIC_{r.choice(['ADD', 'MIN', 'MAX'])} kk[{self.idx(2)}], {self.ie(2)} % 1000")
        elif d > 0 and k < 0.92:
            self.emit(f"IF {self.ie(2)}")
            self.ind += 1
            self.portees.append([])
            self.bloc(r.randint(1, 3), d - 1)
            self.portees.pop()
            self.ind -= 1
            if r.random() < 0.4:
                self.emit(f"ELSE IF {self.ie(2)}")
                self.ind += 1
                self.portees.append([])
                self.bloc(r.randint(1, 2), d - 1)
                self.portees.pop()
                self.ind -= 1
            if r.random() < 0.5:
                self.emit("ELSE")
                self.ind += 1
                self.portees.append([])
                self.bloc(r.randint(1, 2), d - 1)
                self.portees.pop()
                self.ind -= 1
            self.emit("END")
        elif d > 0:
            self.nb += 1
            c = f"c{self.nb}"
            self.emit(f"FOR {c} = 0 UNTIL {r.randint(1, 4)}")
            self.ind += 1
            self.portees.append([c])
            self.bloc(r.randint(1, 3), d - 1)
            self.portees.pop()
            self.ind -= 1
            self.emit("END")
        else:
            self.emit(f"o[gid] = {self.ie()}")

    def programme(self):
        r = self.r
        N = self.N
        self.emit("gid = blockIdx.x * blockDim.x + threadIdx.x")
        self.bloc(r.randint(3, 8), 2)
        liste = lambda f, n=N: ", ".join(f() for _ in range(n))
        a = liste(lambda: str(r.randint(-20, 300)))
        w = liste(lambda: r.choice(['2147483647', '(-2147483647 - 1)', '0']) if r.random() < 0.1
                  else str(r.randint(-9, 9)))
        u = liste(lambda: str(r.choice([0, 1, 127, 255]) if r.random() < 0.3 else r.randint(0, 255)))
        h = liste(lambda: f"{r.randint(-50, 50) / 4}")
        G, B = r.choice([(1, 8), (2, 8), (3, 4), (1, 24), (4, 6)])
        zeros = lambda t, z: f"{t} = [{', '.join([z] * (G * B))}]"
        src = ["KERNEL k(INT[] a, INT32[] w, UINT8[] u, FLOAT32[] h, INT[] o, FLOAT32[] q, UINT8[] s8, "
               "INT32[] s32, INT32[] kk)", *self.lignes, "END", "",
               f"a = [{a}]", f"w = [{w}]", f"u = [{u}]", f"h = [{h}]",
               zeros('o', '0'), zeros('q', 'FLOAT32(0.0)'), zeros('s8', '0'), zeros('s32', '0'),
               "kk = [" + ", ".join(r.choice(['0', '5', '-5', '100']) for _ in range(N)) + "]",
               f"LAUNCH k <<<{G}, {B}>>> (a, w, u, h, o, q, s8, s32, kk)",
               "PRINT o", "PRINT q", "PRINT s8", "PRINT s32", "PRINT kk"]
        return "\n".join(src)


def lancer(source, **opts):
    sortie = []
    erreur = None
    notices = []
    try:
        mc.executer(source, sortie=lambda v: sortie.append(str(v)), courses=False, **opts)
    except mc.ErreurKuc as e:
        erreur = (e.message, e.ligne, e.col, e.ctx)
    notices = [l for l in sortie if l.startswith(("  [C]", "  [OpenCL]"))]
    sortie = [l for l in sortie if not l.startswith(("  [C]", "  [OpenCL]"))]
    return sortie, erreur, notices


def verifier_clang(src):
    """Si clang est la : le .cl genere doit etre accepte par le vrai compilateur OpenCL C 1.2.
    Renvoie None (ok ou clang absent) ou le message d'erreur."""
    import shutil, subprocess, tempfile
    clang = shutil.which('clang')
    if not clang:
        return None
    it = mc.Interprete(lambda v: None, courses=False)
    try:
        it.run(mc.Parser(mc.lexer(src)).programme())
    except mc.ErreurKuc:
        pass           # un programme qui s'arrete sur une erreur a quand meme defini ses kernels
    for nom, (params, corps, _o) in it.kernels.items():
        try:
            texte, _ = mc.ecrire_opencl_source(nom, params, corps, it.fonctions)
        except mc.NonCompilable:
            continue
        with tempfile.NamedTemporaryFile('w', suffix='.cl', delete=False) as f:
            f.write(texte)
        r = subprocess.run([clang, '-x', 'cl', '-cl-std=CL1.2', '-fsyntax-only', '-Xclang',
                            '-finclude-default-header', f.name], capture_output=True, text=True)
        os.unlink(f.name)
        if r.returncode != 0:
            return r.stderr[:1500]
    return None


def main_opencl(n, graine, gen=None):
    """Mode 'opencl' : le .cl (execute sur le CPU par le simulateur) doit donner EXACTEMENT les
    memes sorties que l'emulateur, pour les programmes sans erreur (le OpenCL n'a aucune
    verification a l'execution : un programme qui fait une erreur n'est pas compare)."""
    rnd = random.Random(graine)
    stats = dict(ok=0, erreur_ignoree=0, repli=0, type=0)
    t0 = time.time()
    for k in range(n):
        src = (gen or Gen)(rnd).programme()
        try:
            ref, err_ref, _ = lancer(src)
        except mc.ErreurKuc:
            stats['type'] += 1
            continue
        mauvais = verifier_clang(src)
        if mauvais:
            print("clang refuse le .cl genere :\n", mauvais); print(src); return 1
        if err_ref:
            stats['erreur_ignoree'] += 1
            continue
        cl, err_cl, notices = lancer(src, opencl=True)
        if notices:
            stats['repli'] += 1
            if any('erreur interne' in x for x in notices):
                print(src); print(notices); return 1
            continue
        if (ref, err_ref) != (cl, err_cl):
            print(f"DIVERGENCE OpenCL (programme {k}, graine {graine})\n")
            print(src)
            print("\nEmulateur :", ref, err_ref)
            print("OpenCL    :", cl, err_cl)
            return 1
        stats['ok'] += 1
    print(f"{n} programmes, graine {graine}, {time.time() - t0:.1f} s (mode opencl)")
    print(f"  identiques (emulateur = OpenCL simule) : {stats['ok']}")
    print(f"  ignores car l'emulateur fait une erreur : {stats['erreur_ignoree']}")
    print(f"  rejetes par le verificateur de types : {stats['type']}   repli emulateur : {stats['repli']}")
    print("VERDICT : le OpenCL et l'emulateur sont d'accord sur tout.")
    return 0


def main_reel(n, graine, gen=None):
    """Mode 'reel' (v2.18) : le .cl tourne sur le VRAI appareil OpenCL (--opencl-reel) et doit
    donner les memes sorties que l'emulateur. Detecteur de courses ACTIF : un programme qui a
    une course est arrete par l'emulateur avant l'appareil (sur un vrai GPU, une course n'a pas
    de resultat defini). Les ecarts d'arrondi tolerables sont comptes a part ('proches')."""
    rnd = random.Random(graine)
    st = dict(identiques=0, proches=0, non_lances=0, erreur_emulateur=0, type=0, diverge=0)
    t0 = time.time()
    premiers = []
    for k in range(n):
        src = (gen or Gen)(rnd).programme()
        try:
            sortie = []
            mc.executer(src, sortie=lambda v: sortie.append(str(v)), reel=True)
        except mc.ErreurKuc as e:
            if "DIVERGENCE" in e.message:
                st['diverge'] += 1
                if len(premiers) < 3:
                    premiers.append((k, src, e.message))
            elif e.ligne is not None and ("course" in e.message or "hors limites" in e.message
                                          or "depassement" in e.message or "zero" in e.message):
                st['erreur_emulateur'] += 1
            else:
                st['type'] += 1
            continue
        for l in sortie:
            if "[OPENCL-REEL" not in l:
                continue
            if "exactement le meme" in l:
                st['identiques'] += 1
            elif "resultat proche" in l:
                st['proches'] += 1
            else:
                st['non_lances'] += 1
    print(f"{n} programmes, graine {graine}, {time.time() - t0:.1f} s (mode reel)")
    print(f"  kernels identiques a l'emulateur : {st['identiques']}   proches : {st['proches']}")
    print(f"  non lances (kernel non traduisible, pas de fp64...) : {st['non_lances']}")
    print(f"  programmes arretes par l'emulateur (erreur / course) : {st['erreur_emulateur']}   rejetes (types) : {st['type']}")
    print(f"  DIVERGENCES : {st['diverge']}")
    for k, src, msg in premiers:
        print(f"--- programme {k} (graine {graine}) : {msg}\n{src}")
    print("VERDICT : " + ("l'appareil et l'emulateur sont d'accord sur tout." if not st['diverge']
                          else "DIVERGENCE : voir ci-dessus."))
    return 1 if st['diverge'] else 0


class GenSain(Gen):
    def __init__(self, rnd):
        super().__init__(rnd)
        self.sûr = 1.0


def main(argv):
    n = int(argv[0]) if argv else 60
    graine = int(argv[1]) if len(argv) > 1 else 1
    mode = argv[2] if len(argv) > 2 else ''
    if mode == 'opencl':
        return main_opencl(n, graine)
    if mode == 'reel':
        return main_reel(n, graine)
    if mode == 'opencl-limite':
        return main_opencl(n, graine, GenLimite)
    if mode == 'reel-limite':
        return main_reel(n, graine, GenLimite)
    if mode == 'sain':
        # v2.34.15 : programmes qui TOURNENT (indices, diviseurs et racines sans danger, constantes petites) :
        # on compare alors de vrais calculs, pas seulement des messages d'erreur identiques
        global BIG, FLOATS, F32S, SAIN
        SAIN = True
        BIG = ['255', '1000', '46341', '65536']
        FLOATS = ['0.0', '1.5', '2.25', '0.1', '3.0', '7.75', '(-0.0)']
        F32S = ['0.0', '1.5', '0.1', '1024.0', '(-0.0)', '3.0']
        Generateur = GenSain
    else:
        Generateur = GenLimite if mode == 'limite' else Gen
    rnd = random.Random(graine)
    stats = dict(ok=0, erreur_meme=0, repli=0, type=0)
    t0 = time.time()
    for k in range(n):
        g = Generateur(rnd)
        src = g.programme()
        try:
            ref, err_ref, _ = lancer(src)
        except mc.ErreurKuc as e:       # erreur de syntaxe / de type : programme rejete avant le lancement
            stats['type'] += 1
            continue
        c, err_c, notices = lancer(src, mode_c=True)
        if notices:
            stats['repli'] += 1
            if any('erreur interne' in x for x in notices):
                print(src); print(notices); return 1
            continue
        if (ref, err_ref) != (c, err_c):
            print(f"DIVERGENCE (programme {k}, graine {graine})\n")
            print(src)
            print("\nEmulateur :", ref, err_ref)
            print("C         :", c, err_c)
            return 1
        stats['erreur_meme' if err_ref else 'ok'] += 1
    print(f"{n} programmes, graine {graine}, {time.time() - t0:.1f} s")
    print(f"  identiques sans erreur : {stats['ok']}")
    print(f"  meme erreur (texte, ligne, colonne, thread) : {stats['erreur_meme']}")
    print(f"  rejetes par le verificateur de types : {stats['type']}   repli emulateur : {stats['repli']}")
    print("VERDICT : C et emulateur sont d'accord sur tout.")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
