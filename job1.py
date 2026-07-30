from pymongo import MongoClient

from config import (
    MONGO_URI, DB_NAME, COLL_NAME,
    NGUONG_TUOI, NGUONG_HBA1C, NGUONG_GLUCOSE, NGUONG_BMI,
)

SO_SPLIT = 4    # so map task (M1..M4 trong so do Concept 1)
SO_REDUCE = 2   # so reduce task (R1, R2) -> moi map task ghi ra 2 region

BUCKETS = {
    "Tuổi":         ["<40", "40-49", "50-59", ">=60"],
    "HbA1c":        ["<5.7", "5.7-6.4", ">=6.5"],
    "Đường huyết":  ["<100", "100-125", ">=126"],
    "BMI":          ["<18.5", "18.5-24.9", "25-29.9", ">=30"],
    "Cao huyết áp": ["Không", "Có"],
    "Bệnh tim":     ["Không", "Có"],
    "Giới tính":    ["Female", "Male", "Other"],
    "Hút thuốc":    ["No Info", "current", "ever", "former", "never", "not current"],
}


# len(nguong) = len(nhan) - 1 (vd 3 nguong tuoi -> 4 nhom tuoi)
def nhom(gia_tri, nguong, nhan):
    for t, n in zip(nguong, nhan):
        if gia_tri < t:
            return n
    return nhan[-1]


# InputFormat
def doc_input():
    client = MongoClient(MONGO_URI)
    docs = list(client[DB_NAME][COLL_NAME].find({}, {"_id": 0}))
    client.close()
    return docs


# split: cat du lieu thanh so_split phan deu nhau
def chia_splits(items, so_split):
    n = len(items)
    splits = [] 
    for i in range(so_split):
        dau = i * n // so_split
        cuoi = (i + 1) * n // so_split
        splits.append(items[dau:cuoi])
    return splits


# map: mot record -> danh sach 8 cap ((chi so, nhom), (dem, nhan))
def map_fn(doc):
    y = doc["diabetes"]
    return [
        (("Tuổi", nhom(doc["age"], NGUONG_TUOI, BUCKETS["Tuổi"])), (1, y)),
        (("HbA1c", nhom(doc["HbA1c_level"], NGUONG_HBA1C, BUCKETS["HbA1c"])), (1, y)),
        (("Đường huyết", nhom(doc["blood_glucose_level"], NGUONG_GLUCOSE,
                              BUCKETS["Đường huyết"])), (1, y)),
        (("BMI", nhom(doc["bmi"], NGUONG_BMI, BUCKETS["BMI"])), (1, y)),
        (("Cao huyết áp", "Có" if doc["hypertension"] else "Không"), (1, y)),
        (("Bệnh tim", "Có" if doc["heart_disease"] else "Không"), (1, y)),
        (("Giới tính", doc["gender"]), (1, y)),
        (("Hút thuốc", doc["smoking_history"]), (1, y)),
    ]


# combine: gom cuc bo ngay trong map task, (dem, nhan) -> (tong dem, tong mac)
def combine(pairs):
    g = {}
    for khoa, val in pairs:
        dem, y = val
        if khoa not in g:
            g[khoa] = (0, 0)
        n, mac = g[khoa]
        g[khoa] = (n + dem, mac + y)
    return list(g.items())


# partition: khoa nay ve reduce task nao (cung khoa luon ve cung mot reducer).
# khoa la cap (chi so, nhom), noi hai phan lai roi cong ma ky tu de bam.
def partition(khoa, so_reduce):
    chi_so, ten_nhom = khoa
    return sum(ord(c) for c in chi_so + ten_nhom) % so_reduce


# mot map task: map() -> combine() -> partition() -> Region1..RegionR
def map_task(split, so_reduce):
    pairs = []
    for doc in split:
        pairs += map_fn(doc)
    gom = combine(pairs)

    regions = []
    for r in range(so_reduce):
        regions.append([])
    for khoa, val in gom:
        r = partition(khoa, so_reduce)
        regions[r].append((khoa, val))
    return regions, len(pairs)


# shuffle: reduce task r doc Region r cua tat ca map task, gom theo khoa
def shuffle(cac_map_out, r):
    g = {}
    for regions in cac_map_out:
        for khoa, val in regions[r]:
            if khoa not in g:
                g[khoa] = []
            g[khoa].append(val)
    return g


# reduce: mot khoa -> (tong so, so mac, ty le mac %)
def reduce_fn(values):
    n = 0
    mac = 0
    for dem, y in values:
        n += dem
        mac += y
    return n, mac, 100.0 * mac / n


# mot reduce task: read -> sort -> reduce()
def reduce_task(grouped):
    ket_qua = {}
    for khoa in sorted(grouped):
        ket_qua[khoa] = reduce_fn(grouped[khoa])
    return ket_qua


# OutputFormat
def in_ket_qua(ket_qua):
    for chi_so, cac_nhom in BUCKETS.items():
        print(chi_so + ":")
        for ten_nhom in cac_nhom:
            r = ket_qua.get((chi_so, ten_nhom))
            if r:
                n, mac, ty_le = r
                print(f"  {ten_nhom:<12}: n={n:>6}  mắc={mac:>5}  tỷ lệ mắc={ty_le:>6.2f}%")
        print()


# Toan bo luong MapReduce, tach rieng de app.py dung lai
def chay_pipeline(docs, so_split=SO_SPLIT, so_reduce=SO_REDUCE, log=False):
    splits = chia_splits(docs, so_split)

    map_out = []
    for i, sp in enumerate(splits, 1):
        regions, so_cap = map_task(sp, so_reduce)
        map_out.append(regions)
        if log:
            con = sum(len(r) for r in regions)
            print(f"Map task {i}: {len(sp):>6} bản ghi -> {so_cap:>6} cặp -> combine còn {con:>3} cặp")

    ket_qua = {}
    for r in range(so_reduce):
        grouped = shuffle(map_out, r)
        if log:
            print(f"Reduce task {r + 1}: đọc Region {r + 1} của {len(map_out)} map task -> {len(grouped)} khóa")
        ket_qua.update(reduce_task(grouped))
    return ket_qua


# chay_job = JobTracker: dieu phoi map -> combine/partition -> shuffle -> reduce
def chay_job(so_split=SO_SPLIT, so_reduce=SO_REDUCE):
    docs = doc_input()
    ket_qua = chay_pipeline(docs, so_split, so_reduce, log=True)
    print()
    in_ket_qua(ket_qua)
    return ket_qua


if __name__ == "__main__":
    chay_job()
