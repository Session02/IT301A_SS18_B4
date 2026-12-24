"""Tự kiểm tra: python kiem_tra.py (4 mục). Test do mình tự viết vì đề không kèm bản gốc."""
import copy, random, re, subprocess, sys, time
from bang_ke import (make_offices, merge_two, merge_all, manifest, receive_parcel,
                     parcels_in_window, check_time)

ok_all = True
def check(name, cond):
    global ok_all
    print(("  OK  " if cond else "  LỖI ") + name)
    ok_all &= bool(cond)

def err(fn, *args):
    try: fn(*args)
    except ValueError as e: return str(e)

print("Mục 1: trộn và các bẫy 1-3")
offices = make_offices(); before = copy.deepcopy(offices)
lists = [items for _, items in offices]
acc, cum = [], []; total = 0
for items in lists:
    acc, c = merge_two(acc, items); total += c; cum.append(total)
check("số phép so sánh sau từng bưu cục = 0, 4, 11", cum == [0, 4, 11])
merged, comps = manifest(offices)
check("tổng 8 bưu phẩm, 11 phép so sánh", len(merged) == 8 and comps == 11)
check("bẫy 1: VP1001 trước VP1002 (cùng 07:10)", [c for _, c in merged].index("VP1001") < [c for _, c in merged].index("VP1002"))
check("thứ tự đúng", [c for _, c in merged] == ["VP1006","VP1001","VP1002","VP1003","VP1007","VP1004","VP1005","VP1008"])
check("bẫy 2: không bưu cục / mọi bưu cục rỗng", merge_all([]) == ([], 0) and merge_all([[], []]) == ([], 0))
one = [("07:00", "VP0001")]; res, c = merge_all([one])
check("bẫy 2: một bưu cục trả list mới, 0 so sánh", res == one and res is not one and c == 0)
check("bẫy 3: dữ liệu bưu cục không đổi", offices == before)

print("Mục 2: nhận bưu phẩm, thứ tự lỗi (bẫy 4)")
o = make_offices()
check("nhận vp1009 tại Hà Đông", receive_parcel(o, 2, "vp1009", "09:30") == ("VP1009", "Hà Đông"))
check("mã đã có", err(receive_parcel, o, 1, "VP1001", "12:00") == "Mã bưu phẩm đã có: VP1001")
check("sớm hơn bưu phẩm cuối", err(receive_parcel, o, 3, "VP1010", "11:00") == "Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)")
check("cùng giờ với bưu phẩm cuối vẫn được", receive_parcel(o, 3, "VP1011", "11:30")[0] == "VP1011")
check("bưu cục sai báo trước dù mã, giờ cũng sai", err(receive_parcel, o, 9, "xx", "99:99") == "Bưu cục phải từ 1 đến 3")
check("mã sai báo trước giờ sai", err(receive_parcel, o, 1, "VP12", "99:99") == "Mã bưu phẩm phải có dạng VP và 4 chữ số")
check("giờ sai", err(receive_parcel, o, 1, "VP2000", "22:00") == "Giờ phải có dạng HH:MM từ 06:00 đến 21:00" and not check_time("5:00"))
m, _ = manifest(make_offices())
check("khung giờ tính cả hai đầu", [c for _, c in parcels_in_window(m, "07:10", "08:20")] == ["VP1001","VP1002","VP1003"])
check("khung giờ không có", parcels_in_window(m, "12:00", "13:00") == [])
check("khung giờ ngược", err(parcels_in_window, m, "10:00", "09:00") == "Giờ bắt đầu không được muộn hơn giờ kết thúc")

print("Mục 3: bẫy 5, 20 bưu cục 40.000 bưu phẩm")
random.seed(2)
big = []
for _ in range(20):
    times = sorted(f"{random.randint(6,20):02d}:{random.randint(0,59):02d}" for _ in range(2000))
    big.append([(t, f"VP{random.randint(0,9999):04d}") for t in times])
t0 = time.perf_counter(); res, c = merge_all(big); dt = time.perf_counter() - t0
check(f"trộn 40.000 bưu phẩm trong {dt:.2f}s (< 3s)", dt < 3 and len(res) == 40000)
check("kết quả đã theo giờ", all(res[i][0] <= res[i+1][0] for i in range(len(res)-1)))
src = open("bang_ke.py", encoding="utf-8").read()
check("không dùng sort()/sorted()", ".sort(" not in src and not re.search(r"(?<![A-Za-z_])sorted\(", src))

print("Mục 4: chạy main.py với dữ liệu sai")
inp = "\n".join(["1","2","2","vp1009","09:30","2","1","VP1001","12:00","2","3","VP1010","11:00","2","9","xx","99","3","4","07:00","08:00","4","12:00","13:00","4","10:00","09:00","8","5"]) + "\n"
out = subprocess.run([sys.executable, "main.py"], input=inp, capture_output=True, text=True, timeout=10).stdout
for line in ["1. Cầu Giấy: 3 bưu phẩm", "Đã nhận VP1009 tại bưu cục Hà Đông", "Lỗi: Mã bưu phẩm đã có: VP1001",
             "Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)", "Lỗi: Bưu cục phải từ 1 đến 3",
             "Tổng 9 bưu phẩm, 13 phép so sánh", "Không có bưu phẩm trong khung giờ này",
             "Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc", "Lỗi: Chức năng phải từ 1 đến 5"]:
    check(line, line in out)
check("thoát bình thường", out.rstrip().endswith("Tạm biệt!"))
print("\nĐẠT CẢ 4 MỤC" if ok_all else "\nCÒN LỖI")
sys.exit(0 if ok_all else 1)
