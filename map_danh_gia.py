import json
import math
import sys

from config import COT, K, NGUONG, FILE_TRAIN, FILE_THAM_SO
from map_job2 import vector

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


def doc_train(mean, std):
    with open(FILE_TRAIN, encoding="utf-8") as f:
        docs = [dict(zip(COT, dong.rstrip("\n").split(","))) for dong in f]
    return [(vector(d, mean, std), int(d["diabetes"])) for d in docs]


# map: mot ho so test -> nhan du doan cho ho so do.
# Day la dung phep du doan cua Job 2 nhung chay cho ca lo: do toan bo tap train
# duoc nap san lam du lieu kem nen moi dong test xu ly doc lap voi nhau.
def map_fn(x, mau_train):
    khoang_cach = [(math.dist(v, x), y) for v, y in mau_train]
    gan_nhat = sorted(khoang_cach, key=lay_khoang_cach)[:K]
    so_mac = sum(y for _, y in gan_nhat)
    return 1 if so_mac / K >= NGUONG else 0


def lay_khoang_cach(cap):
    return cap[0]


if __name__ == "__main__":
    with open(FILE_THAM_SO, encoding="utf-8") as f:
        tham_so = json.load(f)
    mean, std = tham_so["mean"], tham_so["std"]
    mau_train = doc_train(mean, std)

    for dong in sys.stdin:
        doc = dict(zip(COT, dong.rstrip("\n").split(",")))
        du_doan = map_fn(vector(doc, mean, std), mau_train)
        print(f"kq\t{doc['diabetes']}\t{du_doan}")
