# KuC quick start (English)

KuC is a small GPU kernel language, written in pure Python (no third-party dependencies). One program runs in three places:

- a **Python emulator** that detects data races (the reference result),
- a **C backend** (gcc + OpenMP),
- an **OpenCL C 1.2 backend** for real GPUs.

**Note:** the language keywords are uppercase English-like words (`KERNEL`, `LAUNCH`, `IF`, `END`), but the error messages and most of the documentation are currently in French. English translations are welcome.

## 1. Install and run an example

```
pip install kuc
kuc --exemples            # writes example programs into ./exemples
kuc exemples/addition.kuc
```

(Or copy the single file `kuc.py` and use `python kuc.py ...`.)

## 2. Your first kernel

Save this as `saxpy.kuc`:

```
KERNEL saxpy(INT[] x, INT[] y, INT a, INT n)
    i = threadIdx
    IF i < n
        y[i] = a * x[i] + y[i]
    END
END

x = [1, 2, 3, 4]
y = [10, 20, 30, 40]
LAUNCH saxpy <<<1, 4>>> (x, y, 2, 4)
PRINT y
```

```
$ kuc saxpy.kuc
[LAUNCH saxpy] 1 bloc(s) x 4 thread(s) = 4 threads
[12, 24, 36, 48]
```

`LAUNCH saxpy <<<1, 4>>>` means: 1 block of 4 threads. Each thread reads its own `threadIdx`. Blocks are indented, closed by `END`.

## 3. The emulator catches data races

```
KERNEL oops(INT[] r)
    r[0] = threadIdx
END

r = ZEROS(1)
LAUNCH oops <<<1, 4>>> (r)
PRINT r
```

```
ERREUR : [ligne 2, col 5 | bloc 0, thread 1] course de donnees sur r[0] : ecrit par bloc 0, thread 0 / ecrit par bloc 0, thread 1 (aucun SYNC entre les deux)
```

("ERREUR ... course de donnees" = "ERROR ... data race": two threads wrote `r[0]` with no `SYNC` between them.)

## 4. Compare the backends

```
kuc --comparer saxpy.kuc                  # emulator vs the C backend
kuc --comparer --opencl saxpy.kuc         # emulator vs the generated OpenCL, run on the CPU
kuc --ecrire-opencl saxpy.kuc             # writes opencl/saxpy.cl
```

## 5. Run on a real OpenCL device

```
kuc --sonde-opencl                        # lists OpenCL devices (and what they support)
kuc saxpy.kuc --opencl-reel               # runs on the device AND compares with the emulator
```

`--opencl-reel` stops with a `DIVERGENCE` message if the device result differs from the emulator. **Always use it on a device you have not validated.** See `docs/GPU_TELEPHONE.md` (in French) for what we measured on a mobile GPU: a Qualcomm Adreno 506 miscomputes some 64-bit integer operations, in a way that depends on the exact shape of the program.

## 6. More

- `kuc --aide` : the short command list.
- `docs/TUTORIEL.md` (French, 10 minutes), `docs/GUIDE_KUC.md` (the whole language), `docs/BIBLIOTHEQUE.md` (the `IMPORT` library).
- Shared memory and synchronization: `SHARED`, `SYNC`; atomics: `ATOMIC_ADD`, `ATOMIC_MIN`, `ATOMIC_MAX`; warp functions: `WARP_SUM`, ...

Feedback, bug reports and hardware reports are welcome (see `CONTRIBUTING.md`).
