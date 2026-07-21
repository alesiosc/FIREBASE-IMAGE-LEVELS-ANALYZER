import os
TMP = r"C:\Users\Cameron\AppData\Local\Temp\opencode"
def rd(n): return open(os.path.join(TMP, n), encoding="utf-8").read().strip()
g = rd("nq_gamma.txt") + "\n\n" + rd("es_gamma.txt")
b = rd("nq_blind.txt") + "\n\n" + rd("es_blind.txt")
open(os.path.join(TMP, "gamma_block.txt"), "w", encoding="utf-8").write(g)
open(os.path.join(TMP, "blind_block.txt"), "w", encoding="utf-8").write(b)
print("gamma", len(g), "blind", len(b))
