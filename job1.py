from pymongo import MongoClient

from config import (
    MONGO_URI, DB_NAME, COLL_NAME, COLL_THONG_KE,
    NGUONG_TUOI, NGUONG_HBA1C, NGUONG_GLUCOSE, NGUONG_BMI,
)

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


# InputFormat: doc toan bo benh nhan tu MongoDB
def doc_input():
    client = MongoClient(MONGO_URI)
    docs = list(client[DB_NAME][COLL_NAME].find({}, {"_id": 0}))
    client.close()
    return docs


# map: mot benh nhan -> 8 cap ((chi so, nhom), (dem, nhan))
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


# gom cac cap sinh ra tu map lai theo khoa, moi khoa mot danh sach gia tri
def gom_theo_khoa(cac_cap):
    g = {}
    for khoa, gia_tri in cac_cap:
        g.setdefault(khoa, []).append(gia_tri)
    return g


# reduce: mot khoa -> (tong so nguoi, so ca mac, ty le mac %)
def reduce_fn(values):
    n = sum(dem for dem, _ in values)
    mac = sum(y for _, y in values)
    return n, mac, 100.0 * mac / n


# OutputFormat: ghi ket qua xuong collection thong_ke de giao dien doc lai
def ghi_output(ket_qua):
    client = MongoClient(MONGO_URI)
    coll = client[DB_NAME][COLL_THONG_KE]
    coll.drop()
    dong = []
    for chi_so, cac_nhom in BUCKETS.items():
        for thu_tu, ten_nhom in enumerate(cac_nhom):
            r = ket_qua.get((chi_so, ten_nhom))
            if not r:
                continue
            n, mac, ty_le = r
            dong.append({"chi_so": chi_so, "nhom": ten_nhom, "thu_tu": thu_tu,
                         "so_nguoi": n, "so_mac": mac, "ty_le": ty_le})
    coll.insert_many(dong)
    client.close()
    return len(dong)


def in_ket_qua(ket_qua):
    for chi_so, cac_nhom in BUCKETS.items():
        print(chi_so + ":")
        for ten_nhom in cac_nhom:
            r = ket_qua.get((chi_so, ten_nhom))
            if r:
                n, mac, ty_le = r
                print(f"  {ten_nhom:<12}: n={n:>6}  mắc={mac:>5}  tỷ lệ mắc={ty_le:>6.2f}%")
        print()


def chay_job():
    docs = doc_input()
    print(f"InputFormat: đọc {len(docs)} bệnh nhân từ {DB_NAME}.{COLL_NAME}")

    cac_cap = []
    for doc in docs:
        cac_cap += map_fn(doc)
    print(f"map: phát ra {len(cac_cap)} cặp (khóa, giá trị)")

    nhom_khoa = gom_theo_khoa(cac_cap)
    print(f"gom theo khóa: {len(nhom_khoa)} khóa")

    ket_qua = {}
    for khoa in sorted(nhom_khoa):
        ket_qua[khoa] = reduce_fn(nhom_khoa[khoa])

    so_dong = ghi_output(ket_qua)
    print(f"OutputFormat: ghi {so_dong} dòng vào {DB_NAME}.{COLL_THONG_KE}\n")
    in_ket_qua(ket_qua)
    return ket_qua


if __name__ == "__main__":
    chay_job()
