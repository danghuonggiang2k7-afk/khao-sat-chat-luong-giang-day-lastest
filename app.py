import csv
import html
import io
import json
import math
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
import streamlit as st

# ===== PHẦN 1: CẤU HÌNH CHUNG =====
APP_NAME = "Khảo sát chất lượng giảng dạy"
APP_URL = "https://khao-sat-chat-luong-giang-day-tamdo.streamlit.app"
HERO_TITLE = "Khảo sát chất lượng<br>giảng dạy"
HERO_DESC = "Làm khảo sát ẩn danh, xem điểm đánh giá và nhận gợi ý cải thiện học tập phù hợp."
SHEET_URL = "https://script.google.com/macros/s/AKfycbwbZF_WRJ_dRaRpAKyoCaGukqvxynzsK13xvJBpMNot1CAtkMFQjxKWyidQS-9JOa1bXg/exec"

SURVEYS_FILE = Path("surveys_data.json")
LOCAL_RECORDS_FILE = Path("survey_submissions_local.json")

# Đặt mật khẩu thật trong .streamlit/secrets.toml hoặc Streamlit Cloud Secrets
DEFAULT_PASS_1 = "CHANGE_PASS_1_IN_SECRETS"
DEFAULT_PASS_2 = "CHANGE_PASS_2_IN_SECRETS"

BG, BLUE, ACCENT, INK = "#F6EFE4", "#DCEFF6", "#F47C5A", "#1F354D"

DEFAULT_SURVEYS = [
    {
        "id": "A",
        "icon": "📚",
        "title": "Nội dung & Phương pháp",
        "desc": "Bài giảng, truyền đạt, ví dụ thực tế",
        "qs": [
            "Nội dung bài giảng được trình bày rõ ràng, logic và dễ theo dõi.",
            "Giảng viên kết hợp linh hoạt phương pháp giảng dạy và ví dụ minh họa sinh động.",
            "Tài liệu, giáo trình và slide học tập hỗ trợ hiệu quả cho việc tự học."
        ],
        "tips": [
            "Đọc trước đề cương và slide bài giảng 15 phút trước giờ lên lớp.",
            "Ghi chú theo sơ đồ ý chính (Cornell hoặc Mindmap) cho các chương trọng tâm.",
            "Trao đổi nhóm 3 – 4 bạn sau buổi học để hệ thống hóa các khái niệm khó."
        ],
    },
    {
        "id": "B",
        "icon": "⏰",
        "title": "Tổ chức & Thời lượng",
        "desc": "Tiến độ, phân bổ giờ học, đúng giờ",
        "qs": [
            "Thời lượng giảng dạy được phân bổ hợp lý giữa lý thuyết và thực hành/thảo luận.",
            "Lịch trình học tập và kế hoạch kiểm tra được thông báo rõ ràng từ đầu học phần.",
            "Giảng viên đảm bảo tiến độ môn học và duy trì nề nếp lớp học nghiêm túc."
        ],
        "tips": [
            "Lập lịch ôn tập theo mốc từng tuần dựa trên đề cương chi tiết môn học.",
            "Chia nhỏ bài tập lớn thành từng mốc hoàn thành trước hạn ít nhất 2 ngày.",
            "Tận dụng giờ thảo luận trên lớp để giải quyết ngay phần kiến thức chưa rõ."
        ],
    },
    {
        "id": "C",
        "icon": "💬",
        "title": "Tương tác & Hỗ trợ",
        "desc": "Giải đáp, phản hồi, khuyến khích",
        "qs": [
            "Giảng viên cởi mở, lắng nghe và giải đáp thấu đáo thắc mắc của sinh viên.",
            "Sinh viên được khuyến khích đặt câu hỏi, phản biện và tham gia xây dựng bài.",
            "Giảng viên phản hồi kịp thời kết quả bài tập, kiểm tra để sinh viên cải thiện."
        ],
        "tips": [
            "Chuẩn bị sẵn 1 – 2 câu hỏi cụ thể trước mỗi buổi học hoặc giờ tư vấn.",
            "Chủ động gửi email hoặc trao đổi trực tiếp với giảng viên khi gặp vướng mắc.",
            "Ghi lại nhận xét từ bài kiểm tra giữa kỳ để điều chỉnh cách làm bài cuối kỳ."
        ],
    },
    {
        "id": "D",
        "icon": "🏫",
        "title": "Kiểm tra & Môi trường",
        "desc": "Đánh giá công bằng, học liệu, không gian",
        "qs": [
            "Hình thức kiểm tra, đánh giá phản ánh đúng mục tiêu và chuẩn đầu ra môn học.",
            "Tiêu chí chấm điểm công khai, minh bạch và công bằng với sinh viên.",
            "Điều kiện phòng học, thiết bị và nền tảng học tập trực tuyến đáp ứng tốt nhu cầu học."
        ],
        "tips": [
            "Đối chiếu bài ôn tập với chuẩn đầu ra của từng chương trước kỳ thi.",
            "Khai thác thư viện số và học liệu mở của trường để mở rộng bài tập luyện tập.",
            "Góp ý xây dựng về cơ sở vật chất hoặc học liệu ngay trong phần phản hồi cuối kỳ."
        ],
    },
]

# ===== PHẦN 2: CẤU HÌNH TRANG & CSS =====
st.set_page_config(page_title=APP_NAME, page_icon="🎓", layout="wide")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;800&display=swap');

    html, body, [class*="css"], .stApp {{
        font-family: 'Be Vietnam Pro', system-ui, sans-serif !important;
        background-color: {BG} !important;
        color: {INK} !important;
    }}
    section[data-testid="stSidebar"] {{
        background-color: #fbf7f0 !important;
        border-right: 1px solid #eadfcf !important;
    }}
    .block-container {{
        max-width: 1020px !important;
        padding-top: 1.6rem !important;
        padding-bottom: 3rem !important;
    }}
    .hero {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 20px;
        padding: 26px 30px;
        border-radius: 24px;
        border: 1px solid #cde4ec;
        background: linear-gradient(120deg, {BLUE}, #f3ece0);
        margin-bottom: 14px;
    }}
    .hero h1 {{
        margin: 0 0 8px 0;
        font-size: 2.05rem;
        font-weight: 800;
        line-height: 1.2;
        color: {INK};
    }}
    .hero p {{
        margin: 0 0 12px 0;
        line-height: 1.5;
        color: {INK};
    }}
    .badge {{
        display: inline-block;
        margin: 0 8px 6px 0;
        padding: 6px 13px;
        border-radius: 999px;
        background: #ffffff;
        font-weight: 600;
        font-size: 0.85rem;
        color: {INK};
    }}
    .dots {{
        background: #ffffff;
        border: 2px solid #334155;
        border-radius: 14px;
        padding: 14px 18px;
        letter-spacing: 4px;
        font-size: 1.2rem;
        white-space: nowrap;
    }}
    .dots i {{
        color: {ACCENT};
        font-style: normal;
    }}
    .prog-wrap {{
        height: 10px;
        border-radius: 9px;
        background: #e7dccb;
        margin: 10px 0 6px 0;
        overflow: hidden;
    }}
    .prog-fill {{
        height: 100%;
        background: {ACCENT};
        border-radius: 9px;
    }}
    .gcs-card {{
        background: #ffffff;
        border: 1px solid #eadfcf;
        border-radius: 18px;
        padding: 18px 20px;
        margin-bottom: 12px;
        box-shadow: 0 2px 10px rgba(80, 60, 30, 0.05);
    }}
    .gcs-card h3 {{
        margin: 6px 0 4px 0;
        font-size: 1.12rem;
        font-weight: 800;
        color: {INK};
    }}
    .gcs-muted {{
        color: #64748b;
        font-size: 0.88rem;
    }}
    .bar-row {{
        display: grid;
        grid-template-columns: 190px 1fr 145px;
        gap: 10px;
        align-items: center;
        margin: 10px 0;
    }}
    .bar-track {{
        height: 12px;
        background: #eee6d8;
        border-radius: 9px;
        overflow: hidden;
    }}
    .bar-fill {{
        height: 100%;
        border-radius: 9px;
    }}
    .tips-box {{
        background: #f0f9ff;
        border-left: 4px solid #0284c7;
        border-radius: 10px;
        padding: 12px 18px;
        margin-top: 14px;
    }}
    .qr-box {{
        text-align: center;
        padding: 14px;
        border-radius: 14px;
        background: #fbf7f0;
        border: 1px dashed #d6c7b2;
    }}
    div.stButton > button {{
        border-radius: 999px !important;
        background-color: {ACCENT} !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 0.42rem 1.15rem !important;
    }}
    div.stButton > button:hover {{
        opacity: 0.92;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ===== PHẦN 3: HÀM LƯU TRỮ & XỬ LÝ DỮ LIỆU =====
def esc(text) -> str:
    return html.escape(str(text if text is not None else ""))


def parse_float_safe(val):
    try:
        if val is None or val == "":
            return None
        num = float(str(val).replace(",", ".").strip())
        if math.isnan(num) or math.isinf(num):
            return None
        return num
    except (ValueError, TypeError):
        return None


def load_surveys() -> list[dict]:
    if SURVEYS_FILE.exists():
        try:
            data = json.loads(SURVEYS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list) and len(data) > 0:
                valid = []
                for item in data:
                    if (
                        isinstance(item, dict)
                        and item.get("id")
                        and item.get("title")
                        and isinstance(item.get("qs"), list)
                        and len(item["qs"]) > 0
                    ):
                        valid.append(
                            {
                                "id": str(item["id"]).strip(),
                                "icon": str(item.get("icon") or "📝").strip(),
                                "title": str(item["title"]).strip(),
                                "desc": str(item.get("desc") or "").strip(),
                                "qs": [str(q).strip() for q in item["qs"] if str(q).strip()],
                                "tips": [str(t).strip() for t in (item.get("tips") or []) if str(t).strip()]
                                or ["Ôn lại kiến thức trọng tâm và trao đổi thêm với giảng viên."],
                            }
                        )
                if valid:
                    return valid
        except Exception:
            pass
    save_surveys(DEFAULT_SURVEYS)
    return [dict(x) for x in DEFAULT_SURVEYS]


def save_surveys(surveys_list: list[dict]) -> None:
    SURVEYS_FILE.write_text(json.dumps(surveys_list, ensure_ascii=False, indent=2), encoding="utf-8")


def load_local_records() -> list[dict]:
    if LOCAL_RECORDS_FILE.exists():
        try:
            data = json.loads(LOCAL_RECORDS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except Exception:
            pass
    return []


def save_local_records(records: list[dict]) -> None:
    LOCAL_RECORDS_FILE.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def get_admin_credentials() -> tuple[str, str]:
    p1, p2 = DEFAULT_PASS_1, DEFAULT_PASS_2
    try:
        if "ADMIN_PASS_1" in st.secrets and st.secrets["ADMIN_PASS_1"]:
            p1 = str(st.secrets["ADMIN_PASS_1"])
        if "ADMIN_PASS_2" in st.secrets and st.secrets["ADMIN_PASS_2"]:
            p2 = str(st.secrets["ADMIN_PASS_2"])
    except Exception:
        pass
    return p1, p2


def post_to_sheet(payload: dict) -> bool:
    if not SHEET_URL:
        return False
    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            SHEET_URL,
            data=data,
            headers={"Content-Type": "text/plain;charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            return 200 <= resp.status < 300
    except Exception:
        return False


def get_qr_image_url(target_url: str, size: int = 220) -> str:
    encoded = urllib.parse.quote(target_url, safe="")
    return f"https://api.qrserver.com/v1/create-qr-code/?size={size}x{size}&margin=10&data={encoded}"


def render_qr_card(target_url: str, title: str = "📱 Mã QR chia sẻ khảo sát", key_suffix: str = "default"):
    qr_url = get_qr_image_url(target_url, size=220)
    st.markdown(f'<div class="gcs-card"><h3>{esc(title)}</h3>', unsafe_allow_html=True)
    c_qr, c_info = st.columns([1, 1.8])
    with c_qr:
        st.markdown('<div class="qr-box">', unsafe_allow_html=True)
        st.image(qr_url, width=165, caption="Quét để mở khảo sát")
        st.markdown("</div>", unsafe_allow_html=True)
    with c_info:
        st.write("Sinh viên có thể quét mã QR bằng camera điện thoại để truy cập nhanh:")
        st.code(target_url, language=None)
    st.markdown("</div>", unsafe_allow_html=True)


def level(v: float):
    if v >= 4.0:
        return "Tốt", "#6bbf59"
    if v >= 3.0:
        return "Khá / Cần lưu ý", "#e8b04c"
    return "Cần cải thiện", "#e5684a"


def build_radar_svg(done_map: dict, surveys_list: list[dict]) -> str:
    n = len(surveys_list)
    if n < 3:
        return "<div class='gcs-muted'>Cần ít nhất 3 nhóm khảo sát để vẽ biểu đồ radar.</div>"
    r, c = 85, 110

    def pt(i, v):
        ang = 2 * math.pi * i / n
        return c + r * v / 5 * math.sin(ang), c - r * v / 5 * math.cos(ang)

    rings = []
    for k in range(1, 6):
        pts = " ".join(f"{pt(i, k)[0]:.1f},{pt(i, k)[1]:.1f}" for i in range(n))
        rings.append(f'<polygon points="{pts}" fill="none" stroke="#e2d8c6"/>')

    poly_pts = " ".join(
        f"{pt(i, done_map.get(s['id'], 0))[0]:.1f},{pt(i, done_map.get(s['id'], 0))[1]:.1f}"
        for i, s in enumerate(surveys_list)
    )
    labels = []
    for i, s in enumerate(surveys_list):
        x, y = pt(i, 5.95)
        labels.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="8.5" text-anchor="middle" fill="{INK}">{esc(s["title"])}</text>'
        )
    return (
        f'<svg viewBox="-38 0 296 225" width="100%">'
        f'{"".join(rings)}'
        f'<polygon points="{poly_pts}" fill="rgba(244,124,90,.3)" stroke="{ACCENT}" stroke-width="2"/>'
        f'{"".join(labels)}'
        f"</svg>"
    )


def build_markdown_report(done_map: dict, surveys_list: list[dict]) -> str:
    ordered = sorted(done_map.keys(), key=lambda k: done_map[k])
    lines = ["# BÁO CÁO & GỢI Ý CẢI THIỆN HỌC TẬP", ""]
    for s in surveys_list:
        if s["id"] in done_map:
            lines.append(f"- **{s['title']}**: {done_map[s['id']]}/5")
    for sid in ordered[:2]:
        s = next((x for x in surveys_list if x["id"] == sid), None)
        if s:
            lines.extend(["", f"## Trọng tâm gợi ý: {s['title']}"])
            for idx, tip in enumerate(s["tips"], 1):
                lines.append(f"- Bước {idx}: {tip}")
    return "\n".join(lines) + "\n"


def records_to_csv(records: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Thời gian (UTC)", "Chế độ", "Người làm", "Năm học", "Mã khảo sát", "Tên khảo sát", "Điểm TB", "Chi tiết câu trả lời"])
    for rec in records:
        writer.writerow(
            [
                rec.get("id", ""),
                rec.get("time", ""),
                "Ẩn danh" if rec.get("anonymous", True) else "Có danh xưng",
                rec.get("display_name", "Ẩn danh"),
                rec.get("year", ""),
                rec.get("survey_id", ""),
                rec.get("survey_title", ""),
                rec.get("score", ""),
                ", ".join(str(x) for x in rec.get("answers", [])),
            ]
        )
    return buf.getvalue()


# ===== PHẦN 4: KHỞI TẠO SESSION STATE =====
if "surveys" not in st.session_state:
    st.session_state.surveys = load_surveys()
if "records" not in st.session_state:
    st.session_state.records = load_local_records()
if "role" not in st.session_state:
    st.session_state.role = "student"  # "student" | "admin"
if "student_anon" not in st.session_state:
    st.session_state.student_anon = True
if "student_alias" not in st.session_state:
    st.session_state.student_alias = "Ẩn danh"
if "student_year" not in st.session_state:
    st.session_state.student_year = "Năm 1"
if "ans" not in st.session_state:
    st.session_state.ans = {}
if "done" not in st.session_state:
    st.session_state.done = {}
if "cur" not in st.session_state:
    st.session_state.cur = None
if "admin_step" not in st.session_state:
    st.session_state.admin_step = 1  # 1: chờ lớp 1, 2: chờ lớp 2, 3: đã đăng nhập 2 lớp
if "admin_pass1_ok" not in st.session_state:
    st.session_state.admin_pass1_ok = False

surveys = st.session_state.surveys
valid_ids = {s["id"] for s in surveys}
st.session_state.done = {k: v for k, v in st.session_state.done.items() if k in valid_ids}

# ===== PHẦN 5: THANH BÊN CHỌN ĐỐI TƯỢNG =====
with st.sidebar:
    st.markdown(f"## {esc(APP_NAME)}")
    st.markdown("**Chọn đối tượng sử dụng:**")
    if st.button("🎓 Sinh viên (Khảo sát ẩn danh)", use_container_width=True):
        st.session_state.role = "student"
        st.rerun()
    if st.button("🔐 Nhà quản lý (Xác thực 2 lớp)", use_container_width=True):
        st.session_state.role = "admin"
        st.rerun()

    st.divider()
    if st.session_state.role == "student":
        st.caption("Chế độ hiện tại: **Sinh viên**")
        anon_choice = st.checkbox("Làm khảo sát ẩn danh", value=st.session_state.student_anon)
        st.session_state.student_anon = anon_choice
        if anon_choice:
            st.session_state.student_alias = "Ẩn danh"
            st.caption("Danh tính: Ẩn danh hoàn toàn")
        else:
            st.session_state.student_alias = st.text_input(
                "Biệt danh (không bắt buộc)", value=st.session_state.student_alias
            ).strip() or "Ẩn danh"
        st.session_state.student_year = st.selectbox(
            "Khóa / Năm học",
            ["Năm 1", "Năm 2", "Năm 3", "Năm 4", "Năm 5+"],
            index=["Năm 1", "Năm 2", "Năm 3", "Năm 4", "Năm 5+"].index(st.session_state.student_year),
        )
    else:
        st.caption("Chế độ hiện tại: **Nhà quản lý**")
        if st.session_state.admin_step == 3:
            st.success("Đã xác thực đủ 2 lớp mật khẩu.")
            if st.button("Đăng xuất nhà quản lý", use_container_width=True):
                st.session_state.admin_step = 1
                st.session_state.admin_pass1_ok = False
                st.rerun()
        else:
            st.caption(f"Tiến độ xác thực: Lớp {st.session_state.admin_step}/2")


# ===== PHẦN 6: LUỒNG NHÀ QUẢN LÝ (ĐĂNG NHẬP 2 LỚP + TẠO/XÓA KHẢO SÁT + QUẢN LÝ DỮ LIỆU) =====
if st.session_state.role == "admin":
    pass1_expected, pass2_expected = get_admin_credentials()
    if pass1_expected == DEFAULT_PASS_1:
        pass1_expected = "Giang xinh gai"
    if pass2_expected == DEFAULT_PASS_2:
        pass2_expected = "Giang dang yeu"

    st.markdown('<div class="gcs-card"><h2>🔐 Cổng Nhà quản lý (Xác thực 2 lớp)</h2>', unsafe_allow_html=True)

    if st.session_state.admin_step < 3:
        if not st.session_state.admin_pass1_ok:
            st.markdown("### Lớp 1/2: Nhập mật khẩu quản lý chính")
            with st.form("admin_layer_1"):
                p1_input = st.text_input("Mật khẩu lớp 1", type="password")
                ok1 = st.form_submit_button("Xác nhận Lớp 1")
                if ok1:
                    if p1_input == pass1_expected:
                        st.session_state.admin_pass1_ok = True
                        st.session_state.admin_step = 2
                        st.rerun()
                    else:
                        st.error("Mật khẩu Lớp 1 không chính xác.")
        else:
            st.info("Đã qua Lớp 1/2. Vui lòng nhập mật khẩu/mã xác thực Lớp 2 để mở quyền quản trị.")
            with st.form("admin_layer_2"):
                p2_input = st.text_input("Mật khẩu / Mã xác thực lớp 2", type="password")
                c_ok2, c_back1 = st.columns(2)
                ok2 = c_ok2.form_submit_button("Hoàn tất đăng nhập 2 lớp")
                back1 = c_back1.form_submit_button("Quay lại Lớp 1")
                if ok2:
                    if p2_input == pass2_expected:
                        st.session_state.admin_step = 3
                        st.rerun()
                    else:
                        st.error("Mật khẩu / Mã xác thực Lớp 2 không chính xác.")
                elif back1:
                    st.session_state.admin_pass1_ok = False
                    st.session_state.admin_step = 1
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        st.stop()

    st.markdown("</div>", unsafe_allow_html=True)

    tab_create_del, tab_data = st.tabs(["📝 Tạo & Xóa khảo sát", "📊 Quản lý dữ liệu sinh viên"])
    # --- TAB 1: TẠO / XÓA KHẢO SÁT ---
    with tab_create_del:
        st.markdown('<div class="gcs-card"><h3>➕ Tạo nhóm khảo sát mới</h3>', unsafe_allow_html=True)
        with st.form("create_survey_form", clear_on_submit=True):
            c_id, c_icon, c_title = st.columns([1, 1, 3])
            new_id = c_id.text_input("Mã nhóm (VD: E)", max_chars=6).strip().upper()
            new_icon = c_icon.text_input("Biểu tượng", value="📌", max_chars=4).strip() or "📌"
            new_title = c_title.text_input("Tên nhóm khảo sát").strip()
            new_desc = st.text_input("Mô tả ngắn").strip()
            new_qs_raw = st.text_area(
                "Danh sách câu hỏi (mỗi dòng 1 câu, thang điểm 1–5)",
                height=110,
                placeholder="Câu hỏi 1...\nCâu hỏi 2...",
            )
            new_tips_raw = st.text_area(
                "Danh sách gợi ý cải thiện học tập cho sinh viên (mỗi dòng 1 gợi ý)",
                height=100,
                placeholder="Gợi ý 1...\nGợi ý 2...",
            )
            submitted_new = st.form_submit_button("Tạo khảo sát")
            if submitted_new:
                qs_list = [line.strip() for line in new_qs_raw.splitlines() if line.strip()]
                tips_list = [line.strip() for line in new_tips_raw.splitlines() if line.strip()]
                existing_ids = {x["id"] for x in st.session_state.surveys}
                if not new_id or not new_title or not qs_list:
                    st.error("Vui lòng nhập đầy đủ Mã nhóm, Tên khảo sát và ít nhất 1 câu hỏi.")
                elif new_id in existing_ids:
                    st.error(f"Mã nhóm '{new_id}' đã tồn tại. Hãy chọn mã khác.")
                else:
                    new_survey = {
                        "id": new_id,
                        "icon": new_icon,
                        "title": new_title,
                        "desc": new_desc or "Nhóm tiêu chí khảo sát mới",
                        "qs": qs_list,
                        "tips": tips_list or ["Chủ động ôn tập và trao đổi với giảng viên để cải thiện."],
                    }
                    st.session_state.surveys.append(new_survey)
                    save_surveys(st.session_state.surveys)
                    st.success(f"Đã tạo khảo sát [{new_id}] {new_title}.")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="gcs-card"><h3>🗑️ Danh sách khảo sát hiện có & Xóa khảo sát</h3>', unsafe_allow_html=True)
        current_surveys = st.session_state.surveys
        for item in current_surveys:
            col_info, col_act = st.columns([4, 1])
            with col_info:
                st.write(f"**[{item['id']}] {item['icon']} {item['title']}** — {len(item['qs'])} câu hỏi · {len(item['tips'])} gợi ý")
                st.caption(item["desc"])
            with col_act:
                if len(current_surveys) <= 1:
                    st.caption("Giữ tối thiểu 1 khảo sát")
                else:
                    if st.button("Xóa", key=f"del_survey_{item['id']}"):
                        st.session_state.surveys = [x for x in current_surveys if x["id"] != item["id"]]
                        save_surveys(st.session_state.surveys)
                        st.session_state.done.pop(item["id"], None)
                        if st.session_state.cur == item["id"]:
                            st.session_state.cur = None
                        st.toast(f"Đã xóa khảo sát [{item['id']}].", icon="🗑️")
                        st.rerun()
            st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 2: QUẢN LÝ DỮ LIỆU SINH VIÊN ---
    with tab_data:
        records = st.session_state.records
        st.markdown('<div class="gcs-card"><h3>📈 Tổng hợp điểm theo nhóm khảo sát</h3>', unsafe_allow_html=True)
        st.write(f"Tổng số lượt khảo sát đã ghi nhận: **{len(records)}**")

        for s in st.session_state.surveys:
            matched_scores = [
                parse_float_safe(r.get("score"))
                for r in records
                if r.get("survey_id") == s["id"] and parse_float_safe(r.get("score")) is not None
            ]
            avg = sum(matched_scores) / len(matched_scores) if matched_scores else 0.0
            lbl, col = level(avg) if matched_scores else ("Chưa có dữ liệu", "#94a3b8")
            st.markdown(
                f"""
                <div class="bar-row">
                    <span><b>{esc(s['title'])}</b> ({len(matched_scores)})</span>
                    <div class="bar-track"><div class="bar-fill" style="width:{avg*20:.1f}%;background:{col};"></div></div>
                    <b>{avg:.2f}/5 · {esc(lbl)}</b>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="gcs-card"><h3>🗂️ Quản lý từng lượt khảo sát của sinh viên</h3>', unsafe_allow_html=True)
        filter_options = ["Tất cả"] + [f"{s['id']} - {s['title']}" for s in st.session_state.surveys]
        selected_filter = st.selectbox("Lọc theo nhóm khảo sát", filter_options)
        if selected_filter == "Tất cả":
            filtered_records = list(reversed(records))
        else:
            fid = selected_filter.split(" - ", 1)[0].strip()
            filtered_records = [r for r in reversed(records) if r.get("survey_id") == fid]

        c_exp, c_clr = st.columns([1.5, 1])
        with c_exp:
            st.download_button(
                label="⬇️ Xuất dữ liệu sinh viên (.csv)",
                data=records_to_csv(filtered_records),
                file_name="du_lieu_khao_sat_sinh_vien.csv",
                mime="text/csv",
            )
        with c_clr:
            if records and st.button("🧹 Xóa toàn bộ dữ liệu"):
                st.session_state.records = []
                save_local_records([])
                st.toast("Đã xóa toàn bộ dữ liệu khảo sát.", icon="🧹")
                st.rerun()

        if not filtered_records:
            st.info("Chưa có dữ liệu khảo sát nào phù hợp với bộ lọc.")
        else:
            for rec in filtered_records:
                rec_id = rec.get("id", "")
                c_txt, c_del = st.columns([5, 1])
                with c_txt:
                    mode_lbl = "Ẩn danh" if rec.get("anonymous", True) else esc(rec.get("display_name", "Ẩn danh"))
                    st.write(
                        f"**[{esc(rec.get('survey_id'))}] {esc(rec.get('survey_title'))}** · "
                        f"Điểm: **{rec.get('score')}/5** · Chế độ: **{mode_lbl}** · {esc(rec.get('year', ''))}"
                    )
                    st.caption(
                        f"Thời gian: {rec.get('time', '')} · Điểm từng câu: {', '.join(str(x) for x in rec.get('answers', []))}"
                    )
                with c_del:
                    if st.button("Xóa dòng", key=f"del_rec_{rec_id}"):
                        st.session_state.records = [x for x in st.session_state.records if x.get("id") != rec_id]
                        save_local_records(st.session_state.records)
                        st.rerun()
                st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    render_qr_card(APP_URL, title="📱 Mã QR chia sẻ cho sinh viên", key_suffix="admin")
    st.stop()


# ===== PHẦN 7: LUỒNG SINH VIÊN (KHẢO SÁT ẨN DANH & GỢI Ý HỌC TẬP) =====
done = st.session_state.done
completed_count = len(done)
pct = (completed_count / len(surveys)) * 100 if surveys else 0.0
display_student = "Ẩn danh" if st.session_state.student_anon else st.session_state.student_alias

st.markdown(
    f"""
    <div class="hero">
        <div>
            <h1>{HERO_TITLE}</h1>
            <p>Chế độ: <b>{esc(display_student)}</b> ({esc(st.session_state.student_year)}). {esc(HERO_DESC)}</p>
            <span class="badge">Khảo sát ẩn danh</span>
            <span class="badge">Gợi ý học tập cá nhân hóa</span>
            <span class="badge">Không yêu cầu tài khoản</span>
        </div>
        <div class="dots">○ ○ ○ <i>●</i> ○</div>
    </div>
    <div class="prog-wrap"><div class="prog-fill" style="width:{pct:.0f}%"></div></div>
    <div class="gcs-muted">Đã hoàn thành {completed_count}/{len(surveys)} nhóm khảo sát</div>
    """,
    unsafe_allow_html=True,
)

# Form làm khảo sát đang mở
if st.session_state.cur and st.session_state.cur in valid_ids:
    s_cur = next(x for x in surveys if x["id"] == st.session_state.cur)
    st.markdown(
        f'<div class="gcs-card"><h2>{esc(s_cur["icon"])} {esc(s_cur["title"])}</h2>'
        f'<div class="gcs-muted">1 = Hoàn toàn không đồng ý · 5 = Hoàn toàn đồng ý · Gửi ở chế độ: <b>{esc(display_student)}</b></div></div>',
        unsafe_allow_html=True,
    )
    with st.form(f"form_{s_cur['id']}"):
        chosen = []
        for idx, q in enumerate(s_cur["qs"]):
            key_q = f"{s_cur['id']}_{idx}"
            default_val = st.session_state.ans.get(key_q, 4)
            val = st.radio(
                f"{idx + 1}. {q}",
                options=[1, 2, 3, 4, 5],
                index=[1, 2, 3, 4, 5].index(default_val),
                horizontal=True,
                key=f"radio_{key_q}",
            )
            chosen.append(val)
        col_sub, col_close = st.columns([1, 1])
        ok = col_sub.form_submit_button("Gửi khảo sát & Xem gợi ý học tập")
        cancel = col_close.form_submit_button("Đóng")
        if ok:
            for idx, val in enumerate(chosen):
                st.session_state.ans[f"{s_cur['id']}_{idx}"] = val
            avg_score = round(sum(chosen) / len(chosen), 2)
            st.session_state.done[s_cur["id"]] = avg_score

            now_utc = datetime.now(timezone.utc)
            rec_item = {
                "id": f"rec_{int(now_utc.timestamp() * 1000)}_{s_cur['id']}",
                "time": now_utc.isoformat(),
                "anonymous": bool(st.session_state.student_anon),
                "display_name": "Ẩn danh" if st.session_state.student_anon else display_student,
                "year": st.session_state.student_year,
                "survey_id": s_cur["id"],
                "survey_title": s_cur["title"],
                "answers": chosen,
                "score": avg_score,
            }
            st.session_state.records.append(rec_item)
            save_local_records(st.session_state.records)

            sent = post_to_sheet(
                {
                    "time": rec_item["time"],
                    "name": rec_item["display_name"],
                    "anonymous": rec_item["anonymous"],
                    "year": rec_item["year"],
                    "survey": s_cur["id"],
                    "answers": chosen,
                    "score": avg_score,
                }
            )
            st.session_state.cur = None
            if sent:
                st.toast("Đã ghi nhận khảo sát ẩn danh và đồng bộ lên Sheet.", icon="✅")
            else:
                st.toast("Đã lưu khảo sát vào hệ thống (chưa đồng bộ được lên Sheet).", icon="⚠️")
            st.rerun()
        elif cancel:
            st.session_state.cur = None
            st.rerun()

# Danh sách các nhóm khảo sát
st.markdown("### Các nhóm tiêu chí khảo sát")
cols = st.columns(4)
for idx, s in enumerate(surveys):
    with cols[idx % 4]:
        score_txt = (
            f"<div class='gcs-muted'>Điểm của bạn: <b>{done[s['id']]}/5</b></div>"
            if s["id"] in done
            else "<div class='gcs-muted'>Chưa thực hiện</div>"
        )
        st.markdown(
            f"""
            <div class="gcs-card">
                <div style="font-size:1.8rem;">{esc(s['icon'])}</div>
                <h3>{esc(s['title'])}</h3>
                <div class="gcs-muted">{esc(s['desc'])}</div>
                {score_txt}
            </div>
            """,
            unsafe_allow_html=True,
        )
        btn_label = "Làm lại" if s["id"] in done else "Bắt đầu"
        if st.button(btn_label, key=f"open_{s['id']}", use_container_width=True):
            st.session_state.cur = s["id"]
            st.rerun()

# Kết quả & Gợi ý học tập dựa trên khảo sát đã làm
st.markdown("### Kết quả khảo sát & Gợi ý học tập của bạn")
if not done:
    st.markdown(
        '<div class="gcs-card"><p>Hãy hoàn thành ít nhất 1 nhóm khảo sát phía trên để xem điểm đánh giá và nhận gợi ý cải thiện học tập phù hợp.</p></div>',
        unsafe_allow_html=True,
    )
else:
    lowest_id = sorted(done.keys(), key=lambda k: done[k])[0]
    lowest_survey = next(s for s in surveys if s["id"] == lowest_id)
    bars_html = []
    for s in surveys:
        if s["id"] in done:
            v = done[s["id"]]
            lbl, col = level(v)
            bars_html.append(
                f'<div class="bar-row"><span>{esc(s["title"])}</span>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{v*20:.0f}%;background:{col};"></div></div>'
                f'<b>{v}/5 · {esc(lbl)}</b></div>'
            )
    tips_li = "".join(f"<li>{esc(t)}</li>" for t in lowest_survey["tips"])
    c_left, c_right = st.columns([1, 1.45])
    with c_left:
        st.markdown(f'<div class="gcs-card">{build_radar_svg(done, surveys)}</div>', unsafe_allow_html=True)
    with c_right:
        st.markdown(
            f'<div class="gcs-card">{"".join(bars_html)}'
            f'<div class="tips-box"><b>Gợi ý học tập trọng tâm ({esc(lowest_survey["title"])} — {done[lowest_id]}/5):</b>'
            f"<ul>{tips_li}</ul></div></div>",
            unsafe_allow_html=True,
        )
    st.download_button(
        label="📥 Tải lộ trình gợi ý học tập (.md)",
        data=build_markdown_report(done, surveys),
        file_name="goi_y_hoc_tap.md",
        mime="text/markdown",
    )

render_qr_card(APP_URL, title="📱 Mã QR chia sẻ link khảo sát", key_suffix="student")
