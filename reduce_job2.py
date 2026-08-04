import sys

from config import COT, K

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


# reduce: Hadoop da sort theo khoang cach nen K dong dau chinh la K nguoi gan
# nhat. Dem so ca mac trong K nguoi do, ben nao nhieu hon thi do la ket qua.
# Job nay khong co khoa: map chi sinh gia tri, reduce gop toan bo thanh mot
# ket qua duy nhat.
def reduce_fn(gan_nhat):
    so_mac = 0
    for dong in gan_nhat:
        ho_so = dict(zip(COT, dong.split("\t")[1].split(",")))
        so_mac += int(ho_so["diabetes"])
    return so_mac


if __name__ == "__main__":
    # phai doc het stdin roi moi dung: neu ngat giua chung thi duong ong voi
    # Hadoop bi dut va job bao loi
    gan_nhat = []
    for dong in sys.stdin:
        if len(gan_nhat) < K:
            gan_nhat.append(dong.rstrip("\n"))

    # dong dau la so phieu mac, K dong sau la can cu dan toi ket qua do
    print(reduce_fn(gan_nhat))
    for dong in gan_nhat:
        print(dong)
