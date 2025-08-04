from login_only import login
from check_sessions import run
import os

driver = login()
if driver:
    print("✅ Đã đăng nhập xong, sẵn sàng thực hiện bước tiếp theo...")
    run(driver)

    # ✅ Gọi session_bet_analyzer.py để phân tích cặp đánh đối
    print("🤖 Đang phân tích cặp đánh đối trong các phiên...")
    os.system("python3 session_bet_analyzer.py")
    print("✅ Đã hoàn tất phân tích.")

else:
    print("❌ Không thể đăng nhập, dừng chương trình.")
