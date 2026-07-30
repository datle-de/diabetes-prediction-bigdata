import math
import random

from pymongo import MongoClient

from config import MONGO_URI, DB_NAME, COLL_NAME
from job1 import chia_splits

SEED = 42
SO_SPLIT = 4          # so map task
TY_LE_TEST = 0.3      # tach train/test 70-30
K = 5                 # so lang gieng gan nhat
SO_MAU_TEST = 1000    # so ho so cham diem, lay ngau nhien tu tap test
NGUONG = 0.5
KHOA = "lang gieng"   # ca job chi co mot khoa

# Dac trung do khoang cach, dung ca 8 truong cua du lieu:
# so thi chuan hoa, chu thi one-hot, bien 0/1 giu nguyen
SO = ["age", "bmi", "HbA1c_level", "blood_glucose_level"]
NHI_PHAN = ["hypertension", "heart_disease"]
GIOI = ["Female", "Male", "Other"]
HUT = ["No Info", "current", "ever", "former", "never", "not current"]


# InputFormat. sort("_id") de thu tu doc co dinh -> tach train/test tai lap duoc
def doc_input():
    client = MongoClient(MONGO_URI)
    docs = list(client[DB_NAME][COLL_NAME].find({}, {"_id": 0}).sort("_id", 1))
    client.close()
    return docs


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
    n = len(docs)
    for c in SO:
        m = sum(d[c] for d in docs) / n
        var = sum((d[c] - m) ** 2 for d in docs) / n
        mean[c] = m
        std[c] = math.sqrt(var) or 1.0
    return mean, std


# record -> vector 15 chieu
def vector(doc, mean, std):
    x = [(doc[c] - mean[c]) / std[c] for c in SO]
    x += [float(doc[c]) for c in NHI_PHAN]
    x += [1.0 if doc["gender"] == g else 0.0 for g in GIOI]
    x += [1.0 if doc["smoking_history"] == h else 0.0 for h in HUT]
    return x


def khoang_cach(a, b):
    tong = 0.0
    for i in range(len(a)):
        tong += (a[i] - b[i]) ** 2
    return math.sqrt(tong)


# map: mot record -> cap (khoang cach toi nguoi can du doan, ho so)
def map_fn(mau, x):
    xi, doc = mau
    return khoang_cach(xi, x), doc


# lay khoang cach ra khoi mot cap, dung lam tieu chi sap xep. Phai chi ro tieu chi
# vi neu hai khoang cach bang nhau, Python se so tiep hai ho so va bao loi.
def lay_khoang_cach(cap):
    return cap[0]


# combine: gom cuc bo trong map task, chi giu K cap gan nhat, bo phan con lai
def combine(cac_cap):
    return sorted(cac_cap, key=lay_khoang_cach)[:K]


# mot map task: map() -> combine() -> Region. Khong partition: ca job chi mot khoa
# nen moi map task chi ghi ra mot Region
def map_task(split, x):
    cac_cap = []
    for mau in split:
        cac_cap.append(map_fn(mau, x))

    region = []
    for cap in combine(cac_cap):
        region.append((KHOA, cap))
    return region


# shuffle: gom output cac map task theo khoa
def shuffle(cac_map_out):
    g = {}
    for region in cac_map_out:
        for khoa, val in region:
            if khoa not in g:
                g[khoa] = []
            g[khoa].append(val)
    return g


# reduce: chon K gan nhat trong so ung vien roi bo phieu da so
def reduce_fn(values):
    gan_nhat = sorted(values, key=lay_khoang_cach)[:K]
    so_mac = 0
    for _, doc in gan_nhat:
        so_mac += doc["diabetes"]
    return so_mac / K, gan_nhat


# du_doan cho mot nguoi = JobTracker: dieu phoi map/combine -> shuffle -> reduce
def du_doan(x, splits):
    map_out = []
    for sp in splits:
        map_out.append(map_task(sp, x))
    gom = shuffle(map_out)
    return reduce_fn(gom[KHOA])


# chuan hoa, vector hoa va chia split. app.py goi lai ham nay tren toan bo du lieu
def chuan_bi(docs, so_split=SO_SPLIT):
    mean, std = thong_ke_chuan_hoa(docs)
    mau = [(vector(d, mean, std), d) for d in docs]
    return chia_splits(mau, so_split), mean, std


# Confusion matrix + Accuracy/Precision/Recall/F1 tren mau lay tu tap test
def danh_gia(mau_test, splits, mean, std):
    tp = fp = tn = fn = 0
    for doc in mau_test:
        p, _ = du_doan(vector(doc, mean, std), splits)
        du_doan_nhan = 1 if p >= NGUONG else 0
        y = doc["diabetes"]
        if du_doan_nhan == 1 and y == 1:
            tp += 1
        elif du_doan_nhan == 1 and y == 0:
            fp += 1
        elif du_doan_nhan == 0 and y == 0:
            tn += 1
        else:
            fn += 1
    acc = (tp + tn) / len(mau_test)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn,
            "acc": acc, "prec": prec, "rec": rec, "f1": f1}


# Moc so sanh: doan tat ca la "khong mac" (ZeroR)
def moc_doan_da_so(mau_test):
    khong_mac = sum(1 for d in mau_test if d["diabetes"] == 0)
    return khong_mac / len(mau_test)


def in_ket_qua(kq, moc):
    print("\nMA TRẬN NHẦM LẪN:")
    print("                  dự đoán MẮC   dự đoán KHÔNG")
    print(f"  thực MẮC   :    TP={kq['tp']:>5}      FN={kq['fn']:>5}")
    print(f"  thực KHÔNG :    FP={kq['fp']:>5}      TN={kq['tn']:>5}")
    print(f"\n  Accuracy : {kq['acc'] * 100:6.2f}%")
    print(f"  Precision: {kq['prec'] * 100:6.2f}%")
    print(f"  Recall   : {kq['rec'] * 100:6.2f}%")
    print(f"  F1       : {kq['f1'] * 100:6.2f}%")
    print(f"\n  Mốc đoán theo đa số (ZeroR): accuracy {moc * 100:.2f}%, recall nhóm mắc = 0")


def chay_job():
    docs = doc_input()
    train, test = tach_train_test(docs)
    splits, mean, std = chuan_bi(train)

    rng = random.Random(SEED)
    mau_test = rng.sample(test, SO_MAU_TEST)
    print(f"Train {len(train)} / Test {len(test)}, chấm trên {len(mau_test)} hồ sơ "
          f"lấy ngẫu nhiên từ tập test")
    print(f"Mỗi hồ sơ là một job MapReduce: {SO_SPLIT} map task, K={K}")

    kq = danh_gia(mau_test, splits, mean, std)
    in_ket_qua(kq, moc_doan_da_so(mau_test))
    return kq


if __name__ == "__main__":
    chay_job()
