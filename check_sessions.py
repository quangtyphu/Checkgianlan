import time
import json
import os
from selenium.webdriver.common.by import By

SESSIONS_FILE = "sessions.json"
OPPOSITE_PAIRS_FILE = "opposite_pairs.json"
SESSION_URL = "https://cmsdaigia.tele68.com/operation/tx/session-list"

# --- Load dữ liệu đã lưu ---
def load_saved_sessions():
    if os.path.exists(SESSIONS_FILE):
        with open(SESSIONS_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    return []

# --- Ghi lại file phiên ---
def save_sessions(data):
    with open(SESSIONS_FILE, "w") as f:
        json.dump(data, f, indent=2)

# --- Ghi lại file cặp đối đầu ---
def save_opposite_pairs(session_id, session_time, pairs):
    if os.path.exists(OPPOSITE_PAIRS_FILE):
        with open(OPPOSITE_PAIRS_FILE, "r") as f:
            data = json.load(f)
    else:
        data = []

    data.append({
        "session_id": session_id,
        "time": session_time,
        "pairs": pairs
    })

    with open(OPPOSITE_PAIRS_FILE, "w") as f:
        json.dump(data, f, indent=2)

# --- Truy cập danh sách phiên ---
def fetch_sessions(driver):
    print("📄 Đang truy cập danh sách phiên...")
    driver.get(SESSION_URL)
    time.sleep(3)

    sessions = []
    try:
        rows = driver.find_elements(By.CSS_SELECTOR, "tbody.ant-table-tbody > tr.ant-table-row")
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 10:
                session_id = cells[0].text.strip()
                start_time = cells[9].text.strip()
                clickable = cells[0].find_element(By.TAG_NAME, "a")

                sessions.append({
                    "id": session_id,
                    "time": start_time,
                    "element": clickable
                })
        return sessions
    except Exception as e:
        print("❌ Lỗi khi lấy danh sách phiên:", e)
        return []

# --- Lấy người chơi trong modal ---
def fetch_players(driver):
    time.sleep(1.5)

    try:
        table = driver.find_element(By.CSS_SELECTOR, "div.ant-modal-body table")
        tbody = table.find_element(By.TAG_NAME, "tbody")

        rows = tbody.find_elements(By.TAG_NAME, "tr")

        players = []
        for i, row in enumerate(rows):
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 6:
                player = {
                    "nickname": cells[0].text.strip(),
                    "tien_cuoc": cells[1].text.strip(),
                    "tien_hoan": cells[2].text.strip(),
                    "cua_dat": cells[3].text.strip(),
                    "tien_thang": cells[4].text.strip(),
                    "thoidiem": cells[5].text.strip()
                }
                print(f"👤 Người chơi {i+1}: {player}")
                players.append(player)

        print(f"✅ Tổng cộng: {len(players)} người chơi.\n")

        # ⛔ Đóng modal bằng nút "OK"
        try:
            ok_buttons = driver.find_elements(By.CSS_SELECTOR, "button.ant-btn-primary")
            for btn in ok_buttons:
                if "OK" in btn.text.strip().upper():
                    btn.click()
                    time.sleep(1)
                    break
        except Exception as e:
            print("⚠️ Không thể đóng modal:", e)

        return players

    except Exception as e:
        print("❌ Lỗi khi lấy người chơi:", e)
        return []

# --- Tìm các cặp đánh đối nhau ---
def find_opposite_pairs(players):
    tai = [p for p in players if p["cua_dat"].upper() == "TAI"]
    xiu = [p for p in players if p["cua_dat"].upper() == "XIU"]

    pairs = []
    for a in tai:
        for b in xiu:
            pairs.append({
                "tai": a["nickname"],
                "xiu": b["nickname"],
                "bet_tai": a["tien_cuoc"],
                "bet_xiu": b["tien_cuoc"]
            })
    return pairs

# --- Vòng lặp mỗi phút ---
def run(driver):
    print("⏳ Bắt đầu kiểm tra phiên mỗi phút...")
    saved = load_saved_sessions()

    while True:
        current = fetch_sessions(driver)
        new_sessions = []

        for s in current[1:]:
            if not any(old["id"] == s["id"] for old in saved):
                print(f"➕ Phiên mới: {s['id']}")
                try:
                    driver.execute_script("arguments[0].click();", s["element"])
                    time.sleep(2)
                except Exception as e:
                    print("❌ Không thể click vào phiên:", e)
                    continue

                players = fetch_players(driver)

                # 🔍 Tìm và in ra các cặp đối nhau
                pairs = find_opposite_pairs(players)
                if pairs:
                    print(f"🔍 Có {len(pairs)} cặp đánh đối nhau:")
                    for i, p in enumerate(pairs, 1):
                        print(f"   ⚔️ Cặp {i}: {p['tai']} (TAI: {p['bet_tai']}) vs {p['xiu']} (XIU: {p['bet_xiu']})")
                    save_opposite_pairs(s["id"], s["time"], pairs)

                session_data = {
                    "id": s["id"],
                    "time": s["time"],
                    "players": players
                }
                new_sessions.append(session_data)

        if new_sessions:
            saved = (saved + new_sessions)[-10:]
            save_sessions(saved)
            print(f"💾 Đã lưu {len(new_sessions)} phiên mới.")
        else:
            print("🔁 Không có phiên mới.")

        time.sleep(60)
