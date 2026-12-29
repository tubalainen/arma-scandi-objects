"""Slår ihop de fyra jackornas resultat till jackor.npz."""
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; ut = {}
for i in range(4): ut.update(np.load(H.parents[2] / f".tmp/nyahus/jacka_{i}.npz"))
np.savez_compressed(H / "jackor.npz", **ut); print(len(ut), (H / "jackor.npz").stat().st_size)
