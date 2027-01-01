# =====================================================================
#  kuc_de_linterieur.py (kuc 2.34.24 ou plus) : « COMMENT KuC EXECUTE UN LAUNCH »            Lance avec : python kuc_de_linterieur.py
# =====================================================================
#  Une fractale de Mandelbrot, LAUNCH <<<256, 256>>> = 256 BLOCS de 256 threads ; un bloc peint une ligne de l'image.
#  KuC distribue les blocs aux coeurs du telephone. Ce programme MESURE, pour chaque bloc, quel coeur l'a execute et de quand a quand
#  (KUC_TRACE_BLOCS), puis en fait une video : a gauche l'image qui se peint bloc apres bloc (la bande de couleur = le coeur),
#  a droite le diagramme du temps : une ligne par coeur, une barre par bloc.
#  Deux repartitions sont comparees, sur le MEME noyau et les MEMES pixels :
#     FIXE     (KUC_PLANNING=static, le comportement habituel) : chaque coeur recoit d'avance un paquet de blocs voisins ;
#     DYNAMIQUE (KUC_PLANNING=dynamic) : chaque coeur prend le bloc suivant des qu'il est libre.
#  Les temps affiches sont des mesures ; la video est ralentie (le facteur est ecrit). Sortie : kuc_interieur.avi (JPEG + son : une note
#  par bloc termine, plus grave ou plus aigue selon le coeur) et kuc_interieur_bilan.png. Demande PIL (deja installe sur le Tecno).
# =====================================================================
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kuc

try:
    from PIL import Image, ImageDraw
except ImportError:
    raise SystemExit("PIL manque : pip install pillow")

L = H = 256
N = L * H
FPS, TAUX = 15, 22050
COULEURS = [(255, 110, 110), (255, 190, 90), (240, 235, 100), (120, 230, 130), (90, 220, 220), (110, 160, 255), (190, 130, 255), (255, 130, 215)]
GAMME = [220.0, 247.5, 277.2, 330.0, 370.0, 440.0, 494.9, 554.4]          # une note par coeur (gamme pentatonique)

NOYAU = """
IMPORT maths
IMPORT complexes
KERNEL fractale(INT[] rgb, INT larg, INT haut, FLOAT cx, FLOAT cy, FLOAT largeur, INT maxi, INT debut, INT fin)
    i = debut + blockIdx * blockDim + threadIdx
    IF i < fin
        px = i % larg
        py = i / larg
        x = cx + (px - larg / 2.0) * largeur / larg
        y = cy + (py - haut / 2.0) * largeur / haut
        zr = 0.0
        zi = 0.0
        n = 0
        mini = 1000.0
        WHILE n < maxi AND zr * zr + zi * zi < 4.0
            IF zr * zr + zi * zi < mini
                mini = zr * zr + zi * zi
            END
            t = c_mul_re(zr, zi, zr, zi) + x
            zi = c_mul_im(zr, zi, zr, zi) + y
            zr = t
            n = n + 1
        END
        IF n == maxi
            u = SQRT(mini) * 7.0
            rgb[3 * i] = INT(60.0 + 45.0 * sin_f(u))
            rgb[3 * i + 1] = INT(50.0 + 35.0 * sin_f(u + 2.1))
            rgb[3 * i + 2] = INT(110.0 + 60.0 * sin_f(u + 4.2))
        ELSE
            lisse = n + 1.0 - log_f(log_f(SQRT(zr * zr + zi * zi))) / 0.6931471805599453
            u = lisse * 0.11
            rgb[3 * i] = INT(150.0 + 105.0 * sin_f(u))
            rgb[3 * i + 1] = INT(150.0 + 105.0 * sin_f(u + 2.1))
            rgb[3 * i + 2] = INT(150.0 + 105.0 * sin_f(u + 4.2))
        END
    END
END
LAUNCH fractale <<<(fin - debut + 255) / 256, 256>>> (rgb, larg, haut, cx, cy, largeur, maxi, debut, fin)
"""
ARGS = dict(larg=L, haut=H, cx=-0.7, cy=0.0, largeur=2.6, maxi=2500)


def mesurer(omp, planning=None):
    """Peint l'image entiere en un seul LAUNCH. Rend (octets de l'image, temps de calcul en C, trace des blocs)."""
    fichier = os.path.join(tempfile.gettempdir(), f"kuc_trace_{os.getpid()}_{omp}_{planning}.txt")
    ancien = {k: os.environ.get(k) for k in ("KUC_TRACE_BLOCS", "KUC_PLANNING")}
    if omp:
        os.environ["KUC_TRACE_BLOCS"] = fichier
    os.environ["KUC_PLANNING"] = planning or "static"
    try:
        s = kuc.Session(NOYAU, mode_c=True, omp=omp)
        try:
            s.definir("rgb", [0] * (3 * N))
            s.garder("rgb")
            s.appeler(debut=0, fin=256, **ARGS)                # echauffement : compilation, demarrage du serveur C
            if os.path.exists(fichier):
                os.remove(fichier)
            meilleur = None
            for _ in range(3):                                  # 3 essais : on garde le plus rapide (le telephone n'est pas tout a fait regulier)
                if os.path.exists(fichier):
                    os.remove(fichier)
                s.appeler(debut=0, fin=N, **ARGS)
                if meilleur is None or s.temps_c < meilleur[0]:
                    trace = lire_trace(fichier) if omp else []
                    meilleur = (s.temps_c, trace)
            image = bytes(s.copier("rgb"))
            return image, meilleur[0], meilleur[1]
        finally:
            s.fermer()
    finally:
        for k, v in ancien.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        if os.path.exists(fichier):
            os.remove(fichier)


def lire_trace(fichier):
    """[(bloc, coeur, debut, fin)] du dernier LAUNCH du fichier de trace."""
    blocs = []
    if not os.path.exists(fichier):
        return blocs
    for ligne in open(fichier):
        m = ligne.split()
        if m and m[0] == "LAUNCH":
            blocs = []
        elif len(m) == 4:
            blocs.append((int(m[0]), int(m[1]), float(m[2]), float(m[3])))
    return blocs


def renumeroter(trace):
    """Les numeros de thread OpenMP, ramenes a 0, 1, 2... dans l'ordre ou ils apparaissent."""
    vus = {}
    for _, c, _, _ in sorted(trace, key=lambda r: r[2]):
        vus.setdefault(c, len(vus))
    return [(b, vus[c], t0, t1) for b, c, t0, t1 in trace], len(vus)


class Scene:
    """Une repartition : la video de son deroulement."""

    def __init__(self, titre, trace, image, tmax, duree):
        self.titre, self.image = titre, image
        self.trace, self.coeurs = renumeroter(trace)
        self.fin = max(t1 for _, _, _, t1 in self.trace)
        self.occupation = sum(t1 - t0 for _, _, t0, t1 in self.trace) / (self.coeurs * self.fin)
        self.tmax, self.duree = tmax, duree
        self.echelle = duree / tmax                              # secondes de video par seconde reelle
        self.par_fin = sorted(self.trace, key=lambda r: r[3])
        self.pic = Image.new("RGB", (L, H), (24, 28, 44))
        self.pointeur = 0
        self.marques = {}

    def lignes_pretes(self, t_reel):
        while self.pointeur < len(self.par_fin) and self.par_fin[self.pointeur][3] <= t_reel:
            b, c, t0, t1 = self.par_fin[self.pointeur]
            self.pic.paste(Image.frombytes("RGB", (L, 1), self.image[b * L * 3:(b + 1) * L * 3]), (0, b))
            self.marques[b] = c
            self.pointeur += 1

    def image_a(self, v):
        t = min(v / self.echelle, self.tmax)
        self.lignes_pretes(t)
        W0 = 8 + L + 12 + 300
        toile = Image.new("RGB", (W0, 28 + H + 40), (11, 16, 32))
        d = ImageDraw.Draw(toile)
        d.text((8, 8), self.titre, fill=(255, 235, 150))
        toile.paste(self.pic, (8, 28))
        for b, c in self.marques.items():                         # bande de couleur = le coeur qui a peint cette ligne
            d.rectangle([0, 28 + b, 5, 28 + b], fill=COULEURS[c % 8])
        gx, gw = 8 + L + 12, 300
        haut_ligne = H / self.coeurs
        for c in range(self.coeurs):
            y0 = 28 + int(c * haut_ligne)
            d.rectangle([gx, y0, gx + gw, y0 + int(haut_ligne) - 2], fill=(20, 26, 44))
            d.text((gx + 2, y0 + 1), f"coeur {c + 1}", fill=(110, 125, 160))
        for b, c, t0, t1 in self.trace:
            if t0 > t:
                continue
            y0 = 28 + int(c * haut_ligne)
            x0 = gx + int(gw * t0 / self.tmax)
            x1 = gx + int(gw * min(t1, t) / self.tmax)
            d.rectangle([x0, y0 + 10, max(x0, x1 - 1), y0 + int(haut_ligne) - 3], fill=COULEURS[c % 8])
        d.text((gx, 28 + H + 4), f"temps reel : {t * 1000:.0f} ms", fill=(235, 235, 235))
        if t >= self.fin:
            d.text((gx, 28 + H + 18), f"FINI en {self.fin * 1000:.0f} ms - coeurs occupes : {self.occupation * 100:.0f} %", fill=(120, 240, 140))
        else:
            d.text((gx, 28 + H + 18), f"ralenti x{self.echelle:.0f}", fill=(140, 155, 190))
        return toile


def carte(lignes, taille):
    toile = Image.new("RGB", taille, (11, 16, 32))
    d = ImageDraw.Draw(toile)
    y = 20
    for texte, couleur in lignes:
        d.text((16, y), texte, fill=couleur)
        y += 18
    return toile


def main():
    coeurs = os.cpu_count() or 1
    print(f"kuc {kuc.VERSION} : {coeurs} coeur(s). Je mesure (3 essais pour chaque ligne)...")
    im1, t1c, _ = mesurer(False)
    print(f"  1 coeur                   : {t1c * 1000:7.1f} ms")
    imf, tf, trf = mesurer(True, "static")
    print(f"  {coeurs} coeurs, repartition FIXE      : {tf * 1000:7.1f} ms  (x{t1c / tf:.1f})")
    imd, td, trd = mesurer(True, "dynamic")
    print(f"  {coeurs} coeurs, repartition DYNAMIQUE : {td * 1000:7.1f} ms  (x{t1c / td:.1f})")
    differents = sum(1 for a, b in zip(im1, imf) if a != b) + sum(1 for a, b in zip(im1, imd) if a != b)
    print(f"pixels differents entre les trois images : {differents}")
    if not trf or not trd:
        raise SystemExit("pas de trace de blocs : ce kuc est trop ancien ? (il faut kuc 2.34.24 ou plus)")

    tmax = max(max(t1 for _, _, _, t1 in trf), max(t1 for _, _, _, t1 in trd))
    A = Scene("Repartition FIXE des blocs", trf, imf, tmax, 8.0)
    B = Scene("Repartition DYNAMIQUE des blocs", trd, imd, tmax, 8.0)
    taille = (8 + L + 12 + 300, 28 + H + 40)
    images = []

    def ajouter(im):
        images.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST).tobytes())

    titre = carte([("COMMENT KuC EXECUTE UN LAUNCH", (255, 235, 150)), ("", (0, 0, 0)),
                   ("LAUNCH fractale <<<256, 256>>>", (230, 230, 230)),
                   ("= 256 BLOCS de 256 threads.", (230, 230, 230)),
                   ("Un bloc peint une ligne de l'image.", (230, 230, 230)), ("", (0, 0, 0)),
                   (f"Ce telephone a {coeurs} coeurs : KuC leur distribue", (180, 200, 255)),
                   ("les blocs. Qui prend quoi, et quand ? On a mesure.", (180, 200, 255)), ("", (0, 0, 0)),
                   ("Meme noyau, memes pixels. Seule change la", (140, 155, 190)), ("repartition des blocs entre les coeurs.", (140, 155, 190))], taille)
    for _ in range(int(FPS * 5)):
        ajouter(titre)
    for sc in (A, B):
        for k in range(int(FPS * (sc.duree + 1.0))):
            ajouter(sc.image_a(k / FPS))
    bilan = carte([("LE BILAN (mesure sur ce telephone)", (255, 235, 150)), ("", (0, 0, 0)),
                   (f"1 coeur                      : {t1c * 1000:6.0f} ms", (230, 230, 230)),
                   (f"{coeurs} coeurs, repartition FIXE      : {tf * 1000:6.0f} ms   x{t1c / tf:.1f}", (255, 190, 90)),
                   (f"{coeurs} coeurs, repartition DYNAMIQUE : {td * 1000:6.0f} ms   x{t1c / td:.1f}", (120, 230, 130)), ("", (0, 0, 0)),
                   (f"coeurs occupes : {A.occupation * 100:.0f} % (fixe)  contre  {B.occupation * 100:.0f} % (dynamique)", (180, 200, 255)),
                   (f"pixels differents entre les images : {differents}", (180, 200, 255)), ("", (0, 0, 0)),
                   ("Les lignes du milieu de la fractale coutent bien plus", (140, 155, 190)),
                   ("cher que celles des bords : avec une repartition fixe,", (140, 155, 190)),
                   ("certains coeurs finissent tot et attendent les autres.", (140, 155, 190))], taille)
    for _ in range(int(FPS * 6)):
        ajouter(bilan)
    bilan.resize((bilan.width * 2, bilan.height * 2), Image.NEAREST).save("kuc_interieur_bilan.png")

    # le son : une note par bloc termine, ton selon le coeur ; silence pendant les cartes
    duree = len(images) / FPS
    nech = int(TAUX * duree)
    son = [0.0] * nech
    t_debut = 5.0
    for sc in (A, B):
        for b, c, t0, t1 in sc.trace:
            debut = int(TAUX * (t_debut + t1 * sc.echelle))
            f = GAMME[c % 8]
            for i in range(int(TAUX * 0.07)):
                j = debut + i
                if j >= nech:
                    break
                son[j] += 0.07 * math.exp(-45.0 * i / TAUX) * math.sin(2 * math.pi * f * i / TAUX)
        t_debut += sc.duree + 1.0
    kuc.ecrire_avi("kuc_interieur.avi", images, taille[0] * 2, taille[1] * 2, FPS, 3, son, TAUX, 65)
    print(f"kuc_interieur.avi ecrit ({duree:.0f} s) et kuc_interieur_bilan.png")


if __name__ == "__main__":
    main()
