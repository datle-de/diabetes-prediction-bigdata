from pymongo import MongoClient

import chay_hadoop
from config import (MONGO_URI, DB_NAME, COLL_THONG_KE, BUCKETS, FILE_INPUT,
                    RA_JOB1)


# doc ket qua reduce: moi dong la "chi so|nhom  so nguoi  so mac  ty le"
def doc_ket_qua(cac_dong):
    ket_qua = {}
    for dong in cac_dong:
        khoa, n, mac, ty_le = dong.split("\t")
        chi_so, ten_nhom = khoa.split("|")
        ket_qua[(chi_so, ten_nhom)] = (int(n), int(mac), float(ty_le))
    return ket_qua


# ghi ket qua xuong collection thong_ke de giao dien doc lai
def ghi_mongo(ket_qua):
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
    cac_dong, nhat_ky = chay_hadoop.chay(
        "map_job1.py", "reduce_job1.py", FILE_INPUT, RA_JOB1)

    vao = chay_hadoop.doc_bo_dem(nhat_ky, "Map input records")
    ra = chay_hadoop.doc_bo_dem(nhat_ky, "Map output records")
    print(f"InputFormat: Hadoop đọc {vao} bệnh nhân từ {FILE_INPUT}")
    print(f"map: phát ra {ra} cặp (khóa, giá trị)")
    print(f"sort: gom về {len(cac_dong)} khóa")

    ket_qua = doc_ket_qua(cac_dong)
    so_dong = ghi_mongo(ket_qua)
    print(f"OutputFormat: {RA_JOB1}, nạp {so_dong} dòng vào "
          f"{DB_NAME}.{COLL_THONG_KE}\n")
    in_ket_qua(ket_qua)
    return ket_qua


if __name__ == "__main__":
    chay_job()
