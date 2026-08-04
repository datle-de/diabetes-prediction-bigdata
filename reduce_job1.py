import sys
from itertools import groupby

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


# reduce: mot khoa -> (tong so nguoi, so ca mac, ty le mac %)
# Moi dong map phat ra la mot nguoi nen dem so dong ra so nguoi, cong nhan ra
# so ca mac.
def reduce_fn(cac_nhan):
    n = len(cac_nhan)
    mac = sum(cac_nhan)
    return n, mac, 100.0 * mac / n


def doc_cap():
    for dong in sys.stdin:
        khoa, gia_tri = dong.rstrip("\n").split("\t")
        yield khoa, int(gia_tri)


def lay_khoa(cap):
    return cap[0]


# Hadoop da sort theo khoa nen cac cap cung khoa nam lien nhau, chi can cat
# theo khoa la duoc danh sach gia tri cua tung khoa.
if __name__ == "__main__":
    for khoa, nhom in groupby(doc_cap(), key=lay_khoa):
        n, mac, ty_le = reduce_fn([gia_tri for _, gia_tri in nhom])
        print(f"{khoa}\t{n}\t{mac}\t{ty_le:.6f}")
