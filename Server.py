# ============================================================
#  SERVER.PY — Chạy trên Render.com (hoặc máy tính của bạn)
#  Nhiệm vụ: Nhận dữ liệu từ app → Ghi vào Google Sheet
# ============================================================

from flask import Flask, request, jsonify
import gspread
from google.oauth2.service_account import Credentials
import os
import json

app = Flask(__name__)

# ----------------------------------------------------------
# CẤU HÌNH — Bạn chỉ cần sửa 2 dòng này
# ----------------------------------------------------------
SHEET_NAME = "NhatKyCongViec"   # <-- Tên file Google Sheet của bạn
# ----------------------------------------------------------

def ket_noi_google_sheet():
    """Kết nối tới Google Sheet bằng file credentials.json"""
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    # Trên Render.com: dùng biến môi trường GOOGLE_CREDS
    # Trên máy local: dùng file credentials.json
    if os.environ.get("GOOGLE_CREDS"):
        creds_dict = json.loads(os.environ["GOOGLE_CREDS"])
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    else:
        creds = Credentials.from_service_account_file("credentials.json", scopes=scopes)

    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).sheet1
    return sheet


@app.route("/", methods=["GET"])
def trang_chu():
    """Kiểm tra server còn sống không"""
    return jsonify({"trang_thai": "Server đang chạy ✅"})


@app.route("/gui-du-lieu", methods=["POST"])
def gui_du_lieu():
    """
    Nhận dữ liệu từ app và ghi vào Google Sheet
    Dữ liệu gửi lên dạng JSON:
    {
        "ngay": "03/03/2026",
        "cong_viec": "Họp nhóm, viết báo cáo",
        "da_lam": "Xong họp, viết được 50% báo cáo"
    }
    """
    try:
        du_lieu = request.get_json()

        # Kiểm tra đủ 3 trường thông tin
        if not du_lieu:
            return jsonify({"loi": "Không có dữ liệu"}), 400

        ngay      = du_lieu.get("ngay", "")
        cong_viec = du_lieu.get("cong_viec", "")
        da_lam    = du_lieu.get("da_lam", "")

        if not ngay or not cong_viec or not da_lam:
            return jsonify({"loi": "Thiếu thông tin, cần có: ngay, cong_viec, da_lam"}), 400

        # Ghi vào Google Sheet
        sheet = ket_noi_google_sheet()

        # Nếu sheet trống, tạo hàng tiêu đề
        if sheet.row_count == 0 or sheet.cell(1, 1).value is None:
            sheet.append_row(["Ngày", "Công việc hôm nay", "Đã làm gì"])

        # Thêm 1 hàng mới
        sheet.append_row([ngay, cong_viec, da_lam])

        print(f"✅ Đã ghi: {ngay} | {cong_viec} | {da_lam}")
        return jsonify({"thanh_cong": True, "thong_bao": "Đã lưu vào Google Sheet!"})

    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return jsonify({"loi": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 Server đang chạy tại http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)