# fft_image.py (v2.34.20) : floute une image avec la FFT en 2 dimensions (kuc.fft2), puis l'enregistre pour la VOIR.
# 1. on fabrique une image 128 x 128 (cercles + bruit) ; 2. fft2 : les frequences de l'image ;
# 3. on ne garde que les basses frequences (un disque autour du centre) ; 4. fft2 inverse : l'image floue.
# Resultat : fft_image.png = [image bruitee | son spectre | image apres filtre]. Demande PIL (deja installe sur le Tecno).
import math
import random
import kuc

N = 128
random.seed(7)
img = [0.0] * (N * N)
for y in range(N):
    for x in range(N):
        v = 0.0
        if (x - 40) ** 2 + (y - 50) ** 2 < 24 ** 2:
            v = 1.0
        if (x - 85) ** 2 + (y - 80) ** 2 < 30 ** 2 and (x - 85) ** 2 + (y - 80) ** 2 > 14 ** 2:
            v = 0.7
        img[y * N + x] = v + random.uniform(-0.35, 0.35)       # + du bruit

re, im = kuc.fft2(img, None, N, N)

# frequences : la case (u, v) vaut la frequence signee (u ou u - N, v ou v - N) ; on garde le disque de rayon R
R = 12
fre, fim = list(re), list(im)
for v in range(N):
    for u in range(N):
        fu = u if u < N // 2 else u - N
        fv = v if v < N // 2 else v - N
        if fu * fu + fv * fv > R * R:
            fre[v * N + u] = 0.0
            fim[v * N + u] = 0.0
flou, _ = kuc.fft2(fre, fim, N, N, inverse=True)

try:
    from PIL import Image
except ImportError:
    raise SystemExit("PIL manque : pip install pillow")


def gris(valeurs, lo=None, hi=None):
    lo = min(valeurs) if lo is None else lo
    hi = max(valeurs) if hi is None else hi
    return [max(0, min(255, int(255 * (v - lo) / (hi - lo)))) for v in valeurs]


# spectre : log de l'amplitude, case (0, 0) deplacee au centre
spec = [0.0] * (N * N)
for v in range(N):
    for u in range(N):
        a = math.log(1.0 + math.hypot(re[v * N + u], im[v * N + u]))
        spec[((v + N // 2) % N) * N + (u + N // 2) % N] = a
g1, g2, g3 = gris(img, -0.5, 1.5), gris(spec), gris(flou, -0.5, 1.5)
sortie = Image.new("L", (3 * N + 8, N), 128)
for i, g in enumerate((g1, g2, g3)):
    p = Image.new("L", (N, N))
    p.putdata(g)
    sortie.paste(p, (i * (N + 4), 0))
sortie = sortie.resize((sortie.width * 3, sortie.height * 3), Image.NEAREST)
sortie.save("fft_image.png")
print("fft_image.png ecrit : image bruitee | spectre | image filtree (disque de rayon", R, "frequences)")
