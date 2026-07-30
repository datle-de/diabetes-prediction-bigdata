from pymongo import MongoClient

from config import MONGO_URI, DB_NAME, COLL_NAME
from job1 import chia_splits

SO_SPLIT = 4

# Bo dieu kien rong: khong rang buoc gi, tra ve toan bo benh nhan.
# Moi khoa la mot rang buoc tren mot chi so; None / list rong = bo qua chi so do.
DIEU_KIEN_RONG = {
    "tuoi": None, "bmi": None, "hba1c": None, "glucose": None,
    "gioi": [], "hut": [], "nhan": None, "cao_ha": None, "benh_tim": None,
}

# ten dieu kien -> ten truong trong MongoDB, dung cho cac dieu kien dang khoang
KHOANG = {
    "tuoi": "age",
    "bmi": "bmi",
    "hba1c": "HbA1c_level",
    "glucose": "blood_glucose_level",
}


# InputFormat
def doc_input():
    client = MongoClient(MONGO_URI)
    docs = list(client[DB_NAME][COLL_NAME].find({}, {"_id": 0}))
    client.close()
    return docs


# mot record co thoa toan bo dieu kien loc khong
def thoa(doc, dk):
    for ten, truong in KHOANG.items():
        khoang = dk[ten]
        if khoang and not (khoang[0] <= doc[truong] <= khoang[1]):
            return False
    if dk["gioi"] and doc["gender"] not in dk["gioi"]:
        return False
    if dk["hut"] and doc["smoking_history"] not in dk["hut"]:
        return False
    if dk["nhan"] is not None and doc["diabetes"] != dk["nhan"]:
        return False
    if dk["cao_ha"] is not None and doc["hypertension"] != dk["cao_ha"]:
        return False
    if dk["benh_tim"] is not None and doc["heart_disease"] != dk["benh_tim"]:
        return False
    return True


# map: record thoa dieu kien -> cap ("khop", record); khong thoa thi bo qua
def map_fn(doc, dk):
    if thoa(doc, dk):
        return [("khop", doc)]
    return []


# mot map task: chi co map(), khong combine va khong partition (ly do: kien_truc.txt)
# nen ca dau ra cua map la mot Region duy nhat
def map_task(split, dk):
    region = []
    for doc in split:
        region += map_fn(doc, dk)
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


# reduce: mot khoa -> (so benh nhan khop, danh sach benh nhan)
def reduce_fn(values):
    return len(values), values


# chay_job = JobTracker. docs truyen tu ngoai vao de app.py doc Mongo mot lan roi loc nhieu lan
def chay_job(dk, docs=None, so_split=SO_SPLIT, log=False):
    if docs is None:
        docs = doc_input()
    splits = chia_splits(docs, so_split)

    map_out = []
    for i, sp in enumerate(splits, 1):
        pairs = map_task(sp, dk)
        map_out.append(pairs)
        if log:
            print(f"Map task {i}: {len(sp):>6} bản ghi -> {len(pairs):>6} khớp")

    grouped = shuffle(map_out)
    if not grouped:
        return 0, []
    return reduce_fn(grouped["khop"])


if __name__ == "__main__":
    # Vi du: nam tren 60 tuoi, da mac benh
    dk = dict(DIEU_KIEN_RONG, tuoi=(60, 120), gioi=["Male"], nhan=1)
    tong, ket_qua = chay_job(dk, log=True)
    print(f"\nTìm thấy {tong} bệnh nhân. 5 dòng đầu:")
    for d in ket_qua[:5]:
        print(" ", d)
