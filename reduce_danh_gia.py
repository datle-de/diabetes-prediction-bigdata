import sys

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


# reduce: cong don ket qua du doan cua ca lo thanh ma tran nham lan roi tinh
# cac do do. Moc so sanh ZeroR (doan tat ca la khong mac) chinh la ty le nguoi
# khong mac trong tap cham, tuc (tn + fp) tren tong.
def reduce_fn(cac_cap):
    tp = fp = tn = fn = 0
    for that, du_doan in cac_cap:
        if du_doan == 1 and that == 1:
            tp += 1
        elif du_doan == 1 and that == 0:
            fp += 1
        elif du_doan == 0 and that == 0:
            tn += 1
        else:
            fn += 1

    n = tp + fp + tn + fn
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    return {
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "acc": (tp + tn) / n,
        "prec": prec,
        "rec": rec,
        "f1": 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0,
        "zeror": (tn + fp) / n,
    }


if __name__ == "__main__":
    cac_cap = []
    for dong in sys.stdin:
        _, that, du_doan = dong.rstrip("\n").split("\t")
        cac_cap.append((int(that), int(du_doan)))

    for ten, gia_tri in reduce_fn(cac_cap).items():
        print(f"{ten}\t{gia_tri}")
