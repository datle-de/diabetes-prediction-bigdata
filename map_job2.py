import json
import math
import sys

from config import COT, SO, NHI_PHAN, GIOI, HUT, FILE_THAM_SO

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


# mot benh nhan -> vecto 15 chieu: 4 chi so so chuan hoa, 2 bien 0/1 giu nguyen,
# gioi tinh 3 cot va hut thuoc 6 cot one-hot
def vector(doc, mean, std):
    x = [(float(doc[c]) - mean[c]) / std[c] for c in SO]
    x += [float(doc[c]) for c in NHI_PHAN]
    x += [1.0 if doc["gender"] == g else 0.0 for g in GIOI]
    x += [1.0 if doc["smoking_history"] == h else 0.0 for h in HUT]
    return x


# map: mot benh nhan -> cap (khoang cach toi nguoi can du doan, ho so nguyen ven)
# Khoang cach lam khoa nen ghi voi do rong co dinh: Hadoop sort khoa theo chuoi,
# co so 0 dan dau thi thu tu chuoi trung voi thu tu so.
def map_fn(dong, x, mean, std):
    doc = dict(zip(COT, dong.split(",")))
    d = math.dist(vector(doc, mean, std), x)
    return f"{d:012.6f}", dong


if __name__ == "__main__":
    # nguoi can du doan va tham so chuan hoa do job2.py ghi ra truoc khi chay job
    with open(FILE_THAM_SO, encoding="utf-8") as f:
        tham_so = json.load(f)
    mean, std, x = tham_so["mean"], tham_so["std"], tham_so["x"]

    for dong in sys.stdin:
        khoa, gia_tri = map_fn(dong.rstrip("\n"), x, mean, std)
        print(khoa + "\t" + gia_tri)
