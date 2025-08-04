import json
import os
from datetime import datetime, timedelta
from itertools import product

SESSIONS_FILE = "sessions.json"
PAIRS_FILE = "bet_pairs.json"
MAX_TTL_MINUTES = 30

# Tải dữ liệu đã lưu
if os.path.exists(PAIRS_FILE):
    with open(PAIRS_FILE, "r") as f:
        pairs_data = json.load(f)
else:
    pairs_data = []

# Đổi sang dict key=(A,B)
pair_dict = {}
for p in pairs_data:
    if isinstance(p, dict) and "A" in p and "B" in p:
        key = tuple(sorted([p["A"], p["B"]]))
        pair_dict[key] = p

# Tải sessions
with open(SESSIONS_FILE, "r") as f:
    sessions = json.load(f)

now = datetime.now()
recent_sessions = []

for s in sessions:
    session_time = datetime.strptime(s["time"], "%d/%m/%y, %I:%M:%S %p")
    diff = (now - session_time).total_seconds() / 60
    if diff <= MAX_TTL_MINUTES:
        recent_sessions.append(s)

def extract_pairs(players):
    tai = [p for p in players if p["cua_dat"].strip().upper() == "TÀI"]
    xiu = [p for p in players if p["cua_dat"].strip().upper() == "XỬU"]
    return list(product(tai, xiu))

# Xử lý
for s in recent_sessions:
    pairs = extract_pairs(s["players"])
    for a, b in pairs:
        key = tuple(sorted([a["nickname"], b["nickname"]]))

        if key in pair_dict:
            pair = pair_dict[key]
            pair["count"] += 1
            pair["ttl"] = MAX_TTL_MINUTES
            pair["bet_A"] += int(a["tien_cuoc"].replace(",", ""))
            pair["bet_B"] += int(b["tien_cuoc"].replace(",", ""))
            pair["last_session"] = s["id"]
        else:
            # reset all pair liên quan
            for k in list(pair_dict):
                if key[0] in k or key[1] in k:
                    del pair_dict[k]

            pair_dict[key] = {
                "A": a["nickname"],
                "B": b["nickname"],
                "bet_A": int(a["tien_cuoc"].replace(",", "")),
                "bet_B": int(b["tien_cuoc"].replace(",", "")),
                "count": 1,
                "ttl": MAX_TTL_MINUTES,
                "last_session": s["id"]
            }

# Giảm TTL và xóa cặp hết hạn
for k in list(pair_dict):
    if pair_dict[k]["ttl"] > 0:
        pair_dict[k]["ttl"] -= 1
    if pair_dict[k]["ttl"] <= 0:
        del pair_dict[k]

# Ghi lại
with open(PAIRS_FILE, "w") as f:
    json.dump(list(pair_dict.values()), f, indent=2, ensure_ascii=False)

print(f"\n✅ Đã lưu {len(pair_dict)} cặp của {len(recent_sessions)} phiên gần nhất vào {PAIRS_FILE}")