import json
import math
import sys

from config import COT, K, NGUONG, FILE_TRAIN, FILE_THAM_SO
from map_job2 import vector

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


# tap train duoc nap san lam du lieu kem, ma hoa mot lan luc mo dau map task
def doc_train(mean, std):
    with open(FILE_TRAIN, encoding="utf-8") as f:
        docs = [dict(zip(COT, dong.rstrip("\n").split(","))) for dong in f]
    return [(vector(d, mean, std), int(d["diabetes"])) for d in docs]


def lay_khoang_cach(cap):
    return cap[0]


# map: mot ho so test -> cap (khoa co dinh, nhan that va nhan du doan).
# Day la dung phep du doan cua Job 2 nhung chay cho ca lo: vi tap train nam san
# trong bo nho nen moi dong test xu ly doc lap voi nhau. Moi ho so co bang
# khoang cach rieng nen phai tu sap xep o day, khong dung chung luong sort cua
# Hadoop nhu Job 2.
def map_fn(dong, mau_train, mean, std):
    doc = dict(zip(COT, dong.split(",")))
    x = vector(doc, mean, std)
    gan_nhat = sorted([(math.dist(v, x), y) for v, y in mau_train],
                      key=lay_khoang_cach)[:K]
    so_mac = sum(y for _, y in gan_nhat)
    du_doan = 1 if so_mac / K >= NGUONG else 0
    return "kq", f"{doc['diabetes']}\t{du_doan}"


if __name__ == "__main__":
    with open(FILE_THAM_SO, encoding="utf-8") as f:
        tham_so = json.load(f)
    mean, std = tham_so["mean"], tham_so["std"]
    mau_train = doc_train(mean, std)

    for dong in sys.stdin:
        khoa, gia_tri = map_fn(dong.rstrip("\n"), mau_train, mean, std)
        print(khoa + "\t" + gia_tri)
