import json
import random
import statistics

import chay_hadoop
from config import (COT, SO, K, NGUONG, SEED, TY_LE_TEST, SO_MAU_TEST,
                    FILE_INPUT, FILE_TRAIN, FILE_TEST, FILE_THAM_SO,
                    RA_JOB2, RA_DANH_GIA)
from map_job2 import vector


# InputFormat: file do load_mongo.py xuat ra tu collection patients
def doc_input(path=FILE_INPUT):
    with open(path, encoding="utf-8") as f:
        return [dict(zip(COT, dong.rstrip("\n").split(","))) for dong in f]


def ghi_file(path, docs):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for d in docs:
            f.write(",".join(d[c] for c in COT) + "\n")


# xao tron tat dinh theo SEED, cat theo TY_LE_TEST
def tach_train_test(docs):
    rng = random.Random(SEED)
    docs = docs[:]
    rng.shuffle(docs)
    n_test = int(len(docs) * TY_LE_TEST)
    return docs[n_test:], docs[:n_test]


# mean/std cua tap dua vao; luc danh gia chi dua tap train vao de khong ro ri test
def thong_ke_chuan_hoa(docs):
    mean, std = {}, {}
    for c in SO:
        cot = [float(d[c]) for d in docs]
        mean[c] = statistics.mean(cot)
        std[c] = statistics.pstdev(cot) or 1.0
    return mean, std


# mapper doc file nay de biet nguoi can du doan va cach chuan hoa
def ghi_tham_so(mean, std, x=None):
    with open(FILE_THAM_SO, "w", encoding="utf-8") as f:
        json.dump({"mean": mean, "std": std, "x": x}, f)


# Mot lan du doan la mot job Hadoop: map do khoang cach tu nguoi nay toi tung
# benh nhan, Hadoop sort theo khoang cach, reduce lay K nguoi dau roi bo phieu.
def du_doan(x, mean, std):
    ghi_tham_so(mean, std, x)
    cac_dong, _ = chay_hadoop.chay("map_job2.py", "reduce_job2.py",
                                   FILE_INPUT, RA_JOB2)
    so_mac, k = cac_dong[0].split("\t")
    lang_gieng = []
    for dong in cac_dong[1:]:
        d, ho_so = dong.split("\t")
        lang_gieng.append((float(d), dict(zip(COT, ho_so.split(",")))))
    return int(so_mac) / int(k), lang_gieng


# Danh gia chay mot job duy nhat cho ca lo: dau vao la cac ho so test, mapper
# nap san tap train, reduce cong don thanh ma tran nham lan.
def danh_gia():
    docs = doc_input()
    train, test = tach_train_test(docs)
    mean, std = thong_ke_chuan_hoa(train)
    mau_test = random.Random(SEED).sample(test, SO_MAU_TEST)

    ghi_file(FILE_TRAIN, train)
    ghi_file(FILE_TEST, mau_test)
    ghi_tham_so(mean, std)

    print(f"Train {len(train)} / Test {len(test)}, chấm trên {len(mau_test)} hồ sơ "
          f"lấy ngẫu nhiên từ tập test")
    print(f"K={K}, ngưỡng kết luận mắc: {NGUONG}")

    cac_dong, _ = chay_hadoop.chay("map_danh_gia.py", "reduce_danh_gia.py",
                                   FILE_TEST, RA_DANH_GIA)
    kq = {}
    for dong in cac_dong:
        ten, gia_tri = dong.split("\t")
        kq[ten] = float(gia_tri)
    return kq


def in_ket_qua(kq):
    print("\nMA TRẬN NHẦM LẪN:")
    print("                  dự đoán MẮC   dự đoán KHÔNG")
    print(f"  thực MẮC   :    TP={kq['tp']:>5.0f}      FN={kq['fn']:>5.0f}")
    print(f"  thực KHÔNG :    FP={kq['fp']:>5.0f}      TN={kq['tn']:>5.0f}")
    print(f"\n  Accuracy : {kq['acc'] * 100:6.2f}%")
    print(f"  Precision: {kq['prec'] * 100:6.2f}%")
    print(f"  Recall   : {kq['rec'] * 100:6.2f}%")
    print(f"  F1       : {kq['f1'] * 100:6.2f}%")
    print(f"\n  Mốc đoán theo đa số (ZeroR): accuracy {kq['zeror'] * 100:.2f}%, "
          f"recall nhóm mắc = 0")


if __name__ == "__main__":
    in_ket_qua(danh_gia())
