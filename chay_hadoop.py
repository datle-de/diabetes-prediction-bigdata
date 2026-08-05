import os
import shutil
import subprocess

from config import HADOOP, STREAMING_JAR, GOC


# Goi mot job MapReduce bang Hadoop Streaming roi doc file ket qua.
# Hadoop lo InputFormat, chia split, shuffle, sort va OutputFormat; phan minh
# viet chi la hai chuong trinh doc stdin ghi stdout.
# Mot reduce task de toan bo du lieu ve chung mot cho truoc khi reduce.
def chay(mapper, reducer, dau_vao, thu_muc_ra):
    shutil.rmtree(thu_muc_ra, ignore_errors=True)

    lenh = [
        HADOOP, "jar", STREAMING_JAR,
        "-mapper", f"python {GOC}/{mapper}",
        "-reducer", f"python {GOC}/{reducer}",
        "-input", dau_vao,
        "-output", thu_muc_ra,
        "-numReduceTasks", "1",
    ]
    print(" ".join(lenh))
    kq = subprocess.run(lenh, capture_output=True, text=True,
                        encoding="utf-8", errors="replace")
    nhat_ky = kq.stderr
    if kq.returncode != 0:
        print(nhat_ky)
        raise RuntimeError(
            f"Hadoop job that bai (returncode={kq.returncode}), xem log Hadoop o tren")

    with open(os.path.join(thu_muc_ra, "part-00000"), encoding="utf-8") as f:
        return f.read().splitlines(), nhat_ky


# Doc mot bo dem cua Hadoop trong nhat ky chay, vd "Map output records"
def doc_bo_dem(nhat_ky, ten):
    for dong in nhat_ky.splitlines():
        if ten + "=" in dong:
            return int(dong.split("=")[1])
    return 0
