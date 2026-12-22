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

# ===== PHẦN 1: CẤU HÌNH HỆ THỐNG =====
UNIT_NAME = "ĐẠI HỌC BÁCH KHOA HÀ NỘI"
APP_NAME = "Khảo sát chất lượng giảng dạy"
SUB_TAG = "UNIVERSITY TEACHING QUALITY ASSESSMENT SYSTEM"
APP_URL = "https://khao-sat-chat-luong-giang-day-tamdo.streamlit.app"
SHEET_URL = "https://script.google.com/macros/s/AKfycbwbZF_WRJ_dRaRpAKyoCaGukqvxynzsK13xvJBpMNot1CAtkMFQjxKWyidQS-9JOa1bXg/exec"

SURVEYS_FILE = Path("surveys_data.json")
LOCAL_RECORDS_FILE = Path("survey_submissions_local.json")

DEFAULT_PASS_1 = "CHANGE_PASS_1_IN_SECRETS"
DEFAULT_PASS_2 = "CHANGE_PASS_2_IN_SECRETS"

DEPARTMENTS = ["SEEE", "SEM", "SME", "SOICT"]

# Bảng màu xanh navy theo giao diện mẫu
BG = "#EEF3F9"
NAVY_DARK = "#0F2744"
NAVY_MED = "#1E467A"
BLUE_ACCENT = "#2563EB"
CYAN_ACCENT = "#06B6D4"
INK = "#0F2744"

DEFAULT_SURVEYS = [
    {
        "id": "N2",
        "icon": "📋",
        "title": "2. Công tác chuẩn bị và tổ chức giảng dạy",
        "desc": "Đề cương, kế hoạch giảng dạy, đúng giờ, phân bổ thời lượng",
        "qs": [
            "Đề cương chi tiết và kế hoạch giảng dạy được công bố rõ ràng, đúng tiến độ.",
            "Thời lượng lý thuyết, thảo luận và thực hành được phân bổ hợp lý.",
            "Giảng viên lên lớp đúng giờ và duy trì nề nếp học tập hiệu quả."
        ],
        "tips": [
            "Xem trước đề cương và mục tiêu buổi học 15 phút trước khi lên lớp.",
            "Lập bảng mốc thời gian ôn tập và nộp bài theo từng tuần.",
            "Chủ động trao đổi sớm nếu gặp vướng mắc về tiến độ hoặc tài liệu."
        ],
    },
    {
        "id": "N3",
        "icon": "📚",
        "title": "3. Nội dung và chất lượng kiến thức",
        "desc": "Tính cập nhật, logic, bám sát chuẩn đầu ra",
        "qs": [
            "Nội dung bài giảng có cấu trúc logic, rõ ràng và dễ hệ thống hóa.",
            "Kiến thức cập nhật, sát với mục tiêu và chuẩn đầu ra của học phần.",
            "Các ví dụ gắn liền với thực tế giúp dễ hiểu và dễ vận dụng."
        ],
        "tips": [
            "Tóm tắt ý chính từng chương bằng sơ đồ tư duy sau mỗi buổi học.",
            "Gắn khái niệm lý thuyết với ví dụ thực tế hoặc bài tập tình huống.",
            "Rà soát lại chuẩn đầu ra học phần để tự kiểm tra mức độ nắm bài."
        ],
    },
    {
        "id": "N4",
        "icon": "🎯",
        "title": "4. Phương pháp và kỹ năng sư phạm",
        "desc": "Cách truyền đạt, dẫn dắt, khơi gợi tư duy",
        "qs": [
            "Phương pháp giảng dạy linh hoạt, thu hút và dễ tiếp thu.",
            "Giảng viên đặt câu hỏi gợi mở giúp sinh viên chủ động suy nghĩ.",
            "Nhịp độ giảng bài phù hợp, nhấn mạnh được các trọng tâm khó."
        ],
        "tips": [
            "Ghi chú riêng những ý giảng viên nhấn mạnh hoặc đặt câu hỏi gợi mở.",
            "Tự giải thích lại một khái niệm khó bằng ngôn ngữ của chính bạn.",
            "Thảo luận nhóm nhỏ để so sánh cách tiếp cận và giải quyết vấn đề."
        ],
    },
    {
        "id": "N5",
        "icon": "🧠",
        "title": "5. Năng lực chuyên môn và truyền đạt",
        "desc": "Am hiểu chuyên môn sâu, diễn đạt mạch lạc",
        "qs": [
            "Giảng viên thể hiện nền tảng chuyên môn vững vàng và cập nhật.",
            "Diễn đạt mạch lạc, chính xác các thuật ngữ và nguyên lý chuyên ngành.",
            "Liên kết tốt kiến thức môn học với các môn liên quan."
        ],
        "tips": [
            "Lập sổ tay thuật ngữ và công thức/nguyên lý cốt lõi của môn học.",
            "Xem lại kiến thức nền tảng của môn tiên quyết khi gặp phần nâng cao.",
            "Tìm đọc thêm tài liệu tham khảo được giảng viên giới thiệu."
        ],
    },
    {
        "id": "N6",
        "icon": "💬",
        "title": "6. Tương tác và hỗ trợ người học",
        "desc": "Lắng nghe, giải đáp thắc mắc, hỗ trợ học tập",
        "qs": [
            "Giảng viên cởi mở, lắng nghe và giải đáp rõ ràng câu hỏi của sinh viên.",
            "Khuyến khích sinh viên phát biểu, phản biện và đóng góp ý kiến.",
            "Có kênh hỗ trợ và định hướng phương pháp học tập kịp thời."
        ],
        "tips": [
            "Chuẩn bị sẵn câu hỏi cụ thể trước giờ học hoặc giờ giải đáp.",
            "Mạnh dạn phát biểu hoặc đặt câu hỏi khi chưa rõ một bước lập luận.",
            "Tận dụng giờ trao đổi với giảng viên để gỡ rối các phần bài tập khó."
        ],
    },
    {
        "id": "N7",
        "icon": "📝",
        "title": "7. Kiểm tra, đánh giá và phản hồi",
        "desc": "Công bằng, minh bạch, phản hồi kịp thời",
        "qs": [
            "Hình thức và nội dung kiểm tra phản ánh đúng chuẩn đầu ra môn học.",
            "Tiêu chí đánh giá và cho điểm rõ ràng, công bằng, minh bạch.",
            "Kết quả và nhận xét bài kiểm tra được phản hồi kịp thời để rút kinh nghiệm."
        ],
        "tips": [
            "Phân tích lỗi sai sau mỗi bài kiểm tra để tránh lặp lại ở kỳ sau.",
            "Đối chiếu bài làm với thang điểm/rubric để hiểu rõ yêu cầu đạt điểm cao.",
            "Luyện đề hoặc bài tập mẫu có cấu trúc tương tự chuẩn đầu ra."
        ],
    },
    {
        "id": "N8",
        "icon": "💻",
        "title": "8. Ứng dụng công nghệ và học liệu số",
        "desc": "LMS, slide, tài liệu số, công cụ hỗ trợ",
        "qs": [
            "Học liệu số, slide và tài liệu tham khảo được cung cấp đầy đủ, dễ truy cập.",
            "Việc sử dụng nền tảng học tập trực tuyến/công cụ số hỗ trợ học tập hiệu quả.",
            "Các công cụ trực quan giúp minh họa rõ ràng nội dung bài học."
        ],
        "tips": [
            "Tải và sắp xếp slide, tài liệu số theo từng tuần ngay từ đầu kỳ.",
            "Sử dụng hiệu quả các công cụ mô phỏng, ghi chú số hoặc nền tảng LMS.",
            "Kiểm tra thông báo trên hệ thống học tập trực tuyến thường xuyên."
        ],
    },
    {
        "id": "N9",
        "icon": "🏫",
        "title": "9. Môi trường và điều kiện học tập",
        "desc": "Phòng học, thiết bị, không gian học tập",
        "qs": [
            "Không gian phòng học thoáng mát, đủ ánh sáng và thuận tiện học tập.",
            "Thiết bị trình chiếu, âm thanh và hạ tầng hỗ trợ hoạt động ổn định.",
            "Môi trường lớp học thân thiện, tôn trọng và thúc đẩy tinh thần học tập."
        ],
        "tips": [
            "Chọn vị trí ngồi phù hợp để quan sát rõ bảng/slide và trao đổi nhóm.",
            "Báo sớm cho ban cán sự lớp hoặc giảng viên nếu thiết bị lớp gặp sự cố.",
            "Giữ gìn không gian học tập chung gọn gàng, tập trung."
        ],
    },
    {
        "id": "N10",
        "icon": "📈",
        "title": "10. Kết quả và hiệu quả học tập",
        "desc": "Mức độ tiếp thu, kỹ năng hình thành sau môn học",
        "qs": [
            "Tôi nắm được kiến thức cốt lõi của học phần sau quá trình học tập.",
            "Kỹ năng phân tích, làm việc nhóm hoặc thực hành được cải thiện rõ rệt.",
            "Tự tin hơn khi áp dụng kiến thức môn học vào bài tập hoặc dự án."
        ],
        "tips": [
            "Tự đánh giá lại các mục tiêu cá nhân đặt ra ở đầu học phần.",
            "Tổng hợp các kỹ năng đã rèn luyện được vào hồ sơ/ghi chú học tập.",
            "Áp dụng kiến thức môn học vào bài tập lớn hoặc đồ án thực tế."
        ],
    },
    {
        "id": "N11",
        "icon": "🤝",
        "title": "11. Đạo đức nghề nghiệp và văn hóa giáo dục",
        "desc": "Tác phong chuẩn mực, tôn trọng người học, công tâm",
        "qs": [
            "Giảng viên có tác phong sư phạm chuẩn mực và ứng xử tôn trọng sinh viên.",
            "Thái độ làm việc tận tâm, khách quan và công tâm trong giảng dạy.",
            "Lan tỏa văn hóa học tập tích cực, liêm chính và hợp tác."
        ],
        "tips": [
            "Duy trì thái độ tôn trọng, cầu thị và liêm chính trong học tập, kiểm tra.",
            "Học hỏi cách làm việc khoa học, chuẩn mực từ môi trường học tập.",
            "Góp phần xây dựng văn hóa trao đổi văn minh trong lớp học."
        ],
    },
    {
        "id": "N12",
        "icon": "⭐",
        "title": "12. Đánh giá tổng thể và mức độ hài lòng",
        "desc": "Mức độ hài lòng chung và đề xuất cải thiện",
        "qs": [
            "Tôi hài lòng với chất lượng giảng dạy tổng thể của học phần này.",
            "Học phần đáp ứng kỳ vọng học tập của bản thân.",
            "Tôi sẵn sàng giới thiệu học phần/phương pháp học tập này cho bạn học."
        ],
        "tips": [
            "Ghi lại 1–2 điểm bạn thấy hiệu quả nhất để duy trì cho các môn tiếp theo.",
            "Đề xuất góp ý xây dựng cụ thể để cải thiện chất lượng học phần.",
            "Xây dựng kế hoạch duy trì nhịp học ổn định cho giai đoạn kế tiếp."
        ],
    },
]

# ===== PHẦN 2: CẤU HÌNH TRANG & CSS XANH NAVY =====
st.set_page_config(page_title=APP_NAME, page_icon="🎓", layout="wide")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {{
        font-family: 'Be Vietnam Pro', system-ui, sans-serif !important;
        background-color: {BG} !important;
        color: {INK} !important;
    }}
    /* Thanh điều hướng trái xanh navy đậm */
    section[data-testid="stSidebar"] {{
        background-color: {NAVY_DARK} !important;
        border-right: 1px solid #1E3A5F !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {{
        color: #F8FAFC !important;
    }}
    /* Sửa lỗi nút trắng trên sidebar: nền xanh nhạt/trắng nhưng chữ xanh navy đậm rõ nét */
    section[data-testid="stSidebar"] div.stButton > button {{
        background-color: #FFFFFF !important;
        color: {NAVY_DARK} !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.5rem 0.9rem !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button p,
    section[data-testid="stSidebar"] div.stButton > button span {{
        color: {NAVY_DARK} !important;
    }}
    section[data-testid="stSidebar"] div.stButton > button:hover {{
        background-color: #E0F2FE !important;
        color: {NAVY_DARK} !important;
    }}
    /* Ô nhập liệu trong sidebar giữ chữ tối trên nền trắng */
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] select,
    section[data-testid="stSidebar"] div[data-baseweb="select"] * {{
        color: {NAVY_DARK} !important;
    }}

    .block-container {{
        max-width: 1120px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
    }}
    /* Banner chính xanh navy đậm */
    .navy-hero {{
        background: linear-gradient(135deg, {NAVY_DARK} 0%, #173763 100%);
        color: #FFFFFF;
        border-radius: 20px;
        padding: 32px 34px;
        box-shadow: 0 10px 26px rgba(15, 39, 68, 0.16);
        margin-bottom: 14px;
    }}
    .navy-hero .eyebrow {{
        font-size: 0.78rem;
        letter-spacing: 1.6px;
        text-transform: uppercase;
        color: #93C5FD;
        font-weight: 700;
        margin-bottom: 10px;
    }}
    .navy-hero h1 {{
        margin: 0 0 14px 0;
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1.2;
        color: #FFFFFF;
    }}
    .navy-hero .lead {{
        font-size: 1.02rem;
        font-weight: 600;
        color: #E2E8F0;
        margin: 0 0 10px 0;
        line-height: 1.55;
    }}
    .navy-hero .sub {{
        font-size: 0.9rem;
        color: #CBD5E1;
        margin: 0 0 24px 0;
        line-height: 1.55;
    }}
    .hero-stats {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 16px;
        padding-top: 16px;
        border-top: 1px solid rgba(255, 255, 255, 0.15);
    }}
    .hero-stat-num {{
        font-size: 1.75rem;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
    }}
    .hero-stat-lbl {{
        font-size: 0.82rem;
        color: #93C5FD;
        margin-top: 4px;
    }}
    /* Thẻ tiêu đề cột phải màu xanh navy */
    .navy-panel-hdr {{
        background: {NAVY_DARK};
        color: #FFFFFF;
        border-radius: 16px;
        padding: 20px 24px;
        font-size: 1.25rem;
        font-weight: 800;
        margin-bottom: 10px;
        box-shadow: 0 6px 18px rgba(15, 39, 68, 0.12);
    }}
    .criteria-list-card {{
        background: #FFFFFF;
        border: 1px solid #DCE6F2;
        border-radius: 16px;
        padding: 14px 18px;
        box-shadow: 0 2px 10px rgba(15, 39, 68, 0.04);
    }}
    .criteria-row {{
        padding: 8px 6px;
        border-bottom: 1px solid #F1F5F9;
        font-size: 0.92rem;
        color: #1E293B;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .criteria-row:last-child {{
        border-bottom: none;
    }}
    .prog-wrap {{
        height: 10px;
        border-radius: 9px;
        background: #D5E2F2;
        margin: 10px 0 6px 0;
        overflow: hidden;
    }}
    .prog-fill {{
        height: 100%;
        background: linear-gradient(90deg, {NAVY_MED}, {CYAN_ACCENT});
        border-radius: 9px;
    }}
    .gcs-card {{
        background: #FFFFFF;
        border: 1px solid #DCE6F2;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 12px;
        box-shadow: 0 2px 10px rgba(15, 39, 68, 0.05);
    }}
    .gcs-card h3 {{
        margin: 4px 0 6px 0;
        font-size: 1.05rem;
        font-weight: 800;
        color: {NAVY_DARK};
    }}
    .gcs-muted {{
        color: #475569;
        font-size: 0.87rem;
    }}
    .bar-row {{
        display: grid;
        grid-template-columns: 230px 1fr 155px;
        gap: 10px;
        align-items: center;
        margin: 10px 0;
    }}
    .bar-track {{
        height: 12px;
        background: #E2E8F0;
        border-radius: 9px;
        overflow: hidden;
    }}
    .bar-fill {{
        height: 100%;
        border-radius: 9px;
    }}
    .tips-box {{
        background: #EFF6FF;
        border-left: 4px solid {NAVY_MED};
        border-radius: 10px;
        padding: 12px 18px;
        margin-top: 14px;
    }}
    .qr-box {{
        text-align: center;
        padding: 14px;
        border-radius: 14px;
        background: #F8FAFC;
        border: 1px dashed #93C5FD;
    }}
    .rank-pill {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        color: #FFFFFF;
    }}
    /* Nút bấm chính trong trang màu xanh dương/navy */
    div.stButton > button {{
        border-radius: 10px !important;
        background-color: {NAVY_MED} !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        padding: 0.48rem 1.2rem !important;
    }}
    div.stButton > button:hover {{
        background-color: {NAVY_DARK} !important;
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


def _normalize_url(url: str | None) -> str:
    if not url:
        return ""
    u = str(url).strip()
    if not u:
        return ""
    if not u.startswith(("http://", "https://")):
        u = "https://" + u
    return u.rstrip("/")


def get_active_app_url(override_url: str | None = None) -> str:
    # 1. Ưu tiên Secrets nếu bạn cấu hình URL web mới trên Streamlit Cloud
    try:
        secret_url = st.secrets.get("APP_URL", "")
        if secret_url:
            return _normalize_url(secret_url)
    except Exception:
        pass

    # 2. Fallback về biến APP_URL ở đầu file (nếu có)
    global_url = globals().get("APP_URL", "")
    if global_url:
        return _normalize_url(global_url)

    # 3. Cuối cùng mới dùng override_url
    return _normalize_url(override_url)


def build_share_url(base_url: str, params: dict | None = None) -> str:
    clean_base = _normalize_url(base_url)
    if not clean_base:
        return ""
    if not params:
        return clean_base
    filtered = {k: v for k, v in params.items() if v not in (None, "")}
    if not filtered:
        return clean_base
    sep = "&" if "?" in clean_base else "?"
    return f"{clean_base}{sep}{urllib.parse.urlencode(filtered)}"


def get_qr_image_url(target_url: str, size: int = 220, cache_tag: str = "") -> str:
    encoded = urllib.parse.quote(target_url, safe="")
    tag = f"&v={urllib.parse.quote(cache_tag, safe='')}" if cache_tag else ""
    return f"https://api.qrserver.com/v1/create-qr-code/?size={size}x{size}&margin=10&data={encoded}{tag}"


def build_qr_png_bytes(target_url: str) -> bytes | None:
    try:
        import qrcode  # type: ignore

        qr = qrcode.QRCode(version=1, box_size=8, border=2)
        qr.add_data(target_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#0F2744", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return None


def render_qr_card(
    target_url: str | None = None,
    title: str = "📱 Mã QR chia sẻ khảo sát",
    key_suffix: str = "default",
    share_params: dict | None = None,
):
    base_url = get_active_app_url(target_url)
    final_url = build_share_url(base_url, share_params)
    qr_bytes = build_qr_png_bytes(final_url) if final_url else None
    qr_url = get_qr_image_url(final_url, size=220, cache_tag=final_url) if final_url else ""

    st.markdown(f'<div class="gcs-card"><h3>{esc(title)}</h3>', unsafe_allow_html=True)
    c_qr, c_info = st.columns([1, 1.8])
    with c_qr:
        st.markdown('<div class="qr-box">', unsafe_allow_html=True)
        if qr_bytes is not None:
            st.image(qr_bytes, width=165, caption="Quét để mở khảo sát")
        elif qr_url:
            st.image(qr_url, width=165, caption="Quét để mở khảo sát")
        else:
            st.caption("Chưa có URL trang web")
        st.markdown("</div>", unsafe_allow_html=True)
    with c_info:
        st.write("Sinh viên có thể quét mã QR bằng camera điện thoại để truy cập nhanh:")
        st.code(final_url or "(chưa cấu hình APP_URL)", language=None)
        if qr_bytes is not None:
            st.download_button(
                label="⬇️ Tải mã QR (.png)",
                data=qr_bytes,
                file_name=f"qr_khao_sat_{key_suffix}.png",
                mime="image/png",
                key=f"dl_qr_{key_suffix}",
            )
    st.markdown("</div>", unsafe_allow_html=True)

def rank_criterion(avg: float) -> tuple[str, str]:
    if avg >= 4.50:
        return "Xuất sắc", "#0D9488"
    if avg >= 4.20:
        return "Tốt", "#0284C7"
    if avg >= 3.40:
        return "Khá", "#06B6D4"
    if avg >= 2.60:
        return "Trung bình", "#D97706"
    return "Cần cải thiện", "#DC2626"


def build_dept_comparison_svg(records: list[dict], surveys_list: list[dict], depts: list[str]) -> str:
    if not surveys_list or not depts:
        return "<div class='gcs-muted'>Chưa đủ dữ liệu để so sánh theo khoa/viện.</div>"

    palette = ["#1D4ED8", "#06B6D4", "#0F2744", "#F59E0B", "#10B981"]
    chart_w, chart_h = 860, 270
    left_pad, top_pad, bottom_pad = 48, 22, 54
    plot_w = chart_w - left_pad - 24
    plot_h = chart_h - top_pad - bottom_pad

    n_grp = len(surveys_list)
    n_dept = len(depts)
    grp_w = plot_w / max(n_grp, 1)
    bar_w = min(14.0, (grp_w * 0.68) / max(n_dept, 1))

    parts = [f'<svg viewBox="0 0 {chart_w} {chart_h}" width="100%">']
    for val in [1, 2, 3, 4, 5]:
        y = top_pad + plot_h * (1.0 - (val - 1) / 4.0)
        parts.append(f'<line x1="{left_pad}" y1="{y:.1f}" x2="{chart_w - 20}" y2="{y:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{left_pad - 8}" y="{y + 4:.1f}" font-size="11" text-anchor="end" fill="#64748B">{val}</text>')

    for gi, s in enumerate(surveys_list):
        grp_start = left_pad + gi * grp_w + (grp_w - n_dept * bar_w) / 2.0
        for di, d in enumerate(depts):
            scores = [
                parse_float_safe(r.get("score"))
                for r in records
                if r.get("survey_id") == s["id"]
                and r.get("dept") == d
                and parse_float_safe(r.get("score")) is not None
            ]
            avg = sum(scores) / len(scores) if scores else 0.0
            clamped = max(1.0, min(5.0, avg)) if scores else 1.0
            bh = plot_h * ((clamped - 1.0) / 4.0) if scores else 0.0
            bx = grp_start + di * bar_w
            by = top_pad + plot_h - bh
            col = palette[di % len(palette)]
            if bh > 0:
                parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w - 1.5:.1f}" height="{bh:.1f}" rx="2" fill="{col}"/>')
        parts.append(
            f'<text x="{left_pad + (gi + 0.5) * grp_w:.1f}" y="{top_pad + plot_h + 18:.1f}" '
            f'font-size="11" text-anchor="middle" fill="{INK}" font-weight="600">{esc(s["id"])}</text>'
        )

    leg_x = left_pad + 10
    leg_y = chart_h - 10
    for di, d in enumerate(depts):
        col = palette[di % len(palette)]
        parts.append(f'<rect x="{leg_x:.1f}" y="{leg_y - 9:.1f}" width="10" height="10" rx="2" fill="{col}"/>')
        parts.append(f'<text x="{leg_x + 14:.1f}" y="{leg_y:.1f}" font-size="11" fill="{INK}">{esc(d)}</text>')
        leg_x += 78

    parts.append("</svg>")
    return "".join(parts)


def build_likert_svg(records: list[dict]) -> str:
    counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    total = 0
    for r in records:
        for ans in r.get("answers", []):
            val = parse_float_safe(ans)
            if val is not None and int(round(val)) in counts:
                counts[int(round(val))] += 1
                total += 1

    w, h = 430, 220
    left_pad, top_pad = 36, 16
    row_h = 36
    max_bar_w = w - left_pad - 75

    parts = [f'<svg viewBox="0 0 {w} {h}" width="100%">']
    for idx, k in enumerate([1, 2, 3, 4, 5]):
        pct_val = (counts[k] / total * 100.0) if total > 0 else 0.0
        bar_len = max_bar_w * min(100.0, pct_val) / 60.0
        y = top_pad + idx * row_h
        parts.append(f'<text x="16" y="{y + 16}" font-size="12" font-weight="700" fill="{INK}">{k}</text>')
        parts.append(f'<rect x="{left_pad}" y="{y + 4}" width="{max_bar_w:.1f}" height="18" rx="4" fill="#F1F5F9"/>')
        if bar_len > 0:
            parts.append(f'<rect x="{left_pad}" y="{y + 4}" width="{bar_len:.1f}" height="18" rx="4" fill="{CYAN_ACCENT}"/>')
        parts.append(
            f'<text x="{left_pad + max_bar_w + 8:.1f}" y="{y + 17}" font-size="11" fill="{INK}">{pct_val:.1f}% ({counts[k]})</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def build_radar_svg(done_map: dict, surveys_list: list[dict]) -> str:
    n = len(surveys_list)
    if n < 3:
        return "<div class='gcs-muted'>Cần ít nhất 3 nhóm tiêu chí để vẽ biểu đồ radar.</div>"
    r, c = 85, 110

    def pt(i, v):
        ang = 2 * math.pi * i / n
        return c + r * v / 5 * math.sin(ang), c - r * v / 5 * math.cos(ang)

    rings = []
    for k in range(1, 6):
        pts = " ".join(f"{pt(i, k)[0]:.1f},{pt(i, k)[1]:.1f}" for i in range(n))
        rings.append(f'<polygon points="{pts}" fill="none" stroke="#CBD5E1"/>')

    poly_pts = " ".join(
        f"{pt(i, done_map.get(s['id'], 0))[0]:.1f},{pt(i, done_map.get(s['id'], 0))[1]:.1f}"
        for i, s in enumerate(surveys_list)
    )
    labels = []
    for i, s in enumerate(surveys_list):
        x, y = pt(i, 5.95)
        labels.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="8.5" text-anchor="middle" fill="{INK}">{esc(s["id"])}</text>'
        )
    return (
        f'<svg viewBox="-35 0 290 225" width="100%">'
        f'{"".join(rings)}'
        f'<polygon points="{poly_pts}" fill="rgba(37, 99, 235, 0.24)" stroke="{BLUE_ACCENT}" stroke-width="2"/>'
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
    writer.writerow(["ID", "Thời gian (UTC)", "Chế độ", "Người làm", "Khoa/Viện", "Năm học", "Mã tiêu chí", "Tên tiêu chí", "Điểm TB", "Chi tiết câu trả lời"])
    for rec in records:
        writer.writerow(
            [
                rec.get("id", ""),
                rec.get("time", ""),
                "Ẩn danh" if rec.get("anonymous", True) else "Có danh xưng",
                rec.get("display_name", "Ẩn danh"),
                rec.get("dept", ""),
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
    st.session_state.role = "student"
if "student_anon" not in st.session_state:
    st.session_state.student_anon = True
if "student_alias" not in st.session_state:
    st.session_state.student_alias = "Ẩn danh"
if "student_dept" not in st.session_state:
    st.session_state.student_dept = DEPARTMENTS[0]
if "student_year" not in st.session_state:
    st.session_state.student_year = "Năm 1"
if "ans" not in st.session_state:
    st.session_state.ans = {}
if "done" not in st.session_state:
    st.session_state.done = {}
if "cur" not in st.session_state:
    st.session_state.cur = None
if "show_survey_cards" not in st.session_state:
    st.session_state.show_survey_cards = False
if "admin_step" not in st.session_state:
    st.session_state.admin_step = 1
if "admin_pass1_ok" not in st.session_state:
    st.session_state.admin_pass1_ok = False
if "admin_section" not in st.session_state:
    st.session_state.admin_section = "Dashboard"

surveys = st.session_state.surveys
valid_ids = {s["id"] for s in surveys}
st.session_state.done = {k: v for k, v in st.session_state.done.items() if k in valid_ids}

# ===== PHẦN 5: THANH ĐIỀU HƯỚNG XANH NAVY BÊN TRÁI =====
with st.sidebar:
    st.markdown(f"### 🎓 {esc(UNIT_NAME)}")
    st.markdown(f"**{esc(APP_NAME)}**")

    if st.session_state.role == "student":
        st.caption(f"Trạng thái: {'Ẩn danh' if st.session_state.student_anon else st.session_state.student_alias} · {st.session_state.student_year}")
        st.divider()
        anon_choice = st.checkbox("Làm khảo sát ẩn danh", value=st.session_state.student_anon)
        st.session_state.student_anon = anon_choice
        if anon_choice:
            st.session_state.student_alias = "Ẩn danh"
        else:
            st.session_state.student_alias = st.text_input(
                "Biệt danh (không bắt buộc)", value=st.session_state.student_alias
            ).strip() or "Ẩn danh"
        st.session_state.student_dept = st.selectbox(
            "1. Khoa / Viện (N1)",
            DEPARTMENTS,
            index=DEPARTMENTS.index(st.session_state.student_dept) if st.session_state.student_dept in DEPARTMENTS else 0,
        )
        st.session_state.student_year = st.selectbox(
            "Khóa / Năm học",
            ["Năm 1", "Năm 2", "Năm 3", "Năm 4", "Năm 5+"],
            index=["Năm 1", "Năm 2", "Năm 3", "Năm 4", "Năm 5+"].index(st.session_state.student_year),
        )
        st.divider()
        if st.button("🎓 Khảo sát (Sinh viên)", use_container_width=True):
            st.session_state.role = "student"
            st.rerun()
        if st.button("🔐 Cổng Nhà quản lý", use_container_width=True):
            st.session_state.role = "admin"
            st.rerun()
    else:
        st.caption("Vai trò: Nhà quản lý")
        st.divider()
        if st.session_state.admin_step == 3:
            nav_items = [
                ("Dashboard", "📊 Dashboard"),
                ("Quản lý khảo sát", "📝 Quản lý khảo sát"),
                ("Dữ liệu sinh viên", "🗂️ Dữ liệu sinh viên"),
            ]
            for sec_key, sec_lbl in nav_items:
                if st.button(sec_lbl, key=f"nav_{sec_key}", use_container_width=True):
                    st.session_state.admin_section = sec_key
                    st.rerun()
            st.divider()
            if st.button("🚪 Đăng xuất quản lý", use_container_width=True):
                st.session_state.admin_step = 1
                st.session_state.admin_pass1_ok = False
                st.rerun()
        else:
            st.caption(f"Tiến độ xác thực: Lớp {st.session_state.admin_step}/2")
        if st.button("🎓 Về trang Sinh viên", use_container_width=True):
            st.session_state.role = "student"
            st.rerun()


# ===== PHẦN 6: LUỒNG NHÀ QUẢN LÝ (XÁC THỰC 2 LỚP + DASHBOARD + TẠO/XÓA + DỮ LIỆU) =====
if st.session_state.role == "admin":
    pass1_expected, pass2_expected = get_admin_credentials()
    if pass1_expected == DEFAULT_PASS_1:
        pass1_expected = "Giang xinh gai"
    if pass2_expected == DEFAULT_PASS_2:
        pass2_expected = "Giang dang yeu"

    if st.session_state.admin_step < 3:
        st.markdown('<div class="gcs-card"><h2>🔐 Cổng Nhà quản lý (Xác thực 2 lớp)</h2>', unsafe_allow_html=True)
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

    records = st.session_state.records

    if st.session_state.admin_section == "Dashboard":
        st.markdown(
            '<div class="gcs-card"><h3>So sánh kết quả giữa các khoa / viện</h3>'
            '<div class="gcs-muted">Điểm trung bình từng nhóm tiêu chí theo khoa/viện</div>'
            f'{build_dept_comparison_svg(records, st.session_state.surveys, DEPARTMENTS)}</div>',
            unsafe_allow_html=True,
        )

        c_likert, c_rank = st.columns([1, 1.45])
        with c_likert:
            st.markdown(
                '<div class="gcs-card"><h3>Phân bố lựa chọn theo mức Likert</h3>'
                '<div class="gcs-muted">Tỷ lệ % trên tổng số câu trả lời có điểm</div>'
                f'{build_likert_svg(records)}</div>',
                unsafe_allow_html=True,
            )

        with c_rank:
            rows_html = []
            for s in st.session_state.surveys:
                scores = [
                    parse_float_safe(r.get("score"))
                    for r in records
                    if r.get("survey_id") == s["id"] and parse_float_safe(r.get("score")) is not None
                ]
                if scores:
                    avg = sum(scores) / len(scores)
                    lbl, col = rank_criterion(avg)
                    avg_str = f"{avg:.2f}".replace(".", ",")
                else:
                    lbl, col = "Chưa có dữ liệu", "#94A3B8"
                    avg_str = "0,00"
                rows_html.append(
                    f"<tr>"
                    f"<td style='padding:7px 6px;border-bottom:1px solid #F1F5F9;'>{esc(s['title'])}</td>"
                    f"<td style='padding:7px 6px;border-bottom:1px solid #F1F5F9;text-align:right;font-weight:700;'>{avg_str}</td>"
                    f"<td style='padding:7px 6px;border-bottom:1px solid #F1F5F9;text-align:right;'>"
                    f"<span class='rank-pill' style='background:{col};'>{esc(lbl)}</span></td>"
                    f"</tr>"
                )
            table_html = (
                "<table style='width:100%;border-collapse:collapse;font-size:0.9rem;'>"
                "<thead><tr style='color:#64748B;border-bottom:1px solid #E2E8F0;'>"
                "<th style='text-align:left;padding:6px;'>Nhóm tiêu chí</th>"
                "<th style='text-align:right;padding:6px;'>Điểm TB</th>"
                "<th style='text-align:right;padding:6px;'>Xếp loại</th>"
                "</tr></thead>"
                f"<tbody>{''.join(rows_html)}</tbody></table>"
            )
            st.markdown(
                '<div class="gcs-card"><h3>Xếp loại mức độ đạt được của các tiêu chí</h3>'
                '<div class="gcs-muted">Quy ước phân loại tham khảo do nhà trường cấu hình</div>'
                f"{table_html}</div>",
                unsafe_allow_html=True,
            )

    elif st.session_state.admin_section == "Quản lý khảo sát":
        st.markdown('<div class="gcs-card"><h3>➕ Tạo nhóm tiêu chí khảo sát mới</h3>', unsafe_allow_html=True)
        with st.form("create_survey_form", clear_on_submit=True):
            c_id, c_icon, c_title = st.columns([1, 1, 3])
            new_id = c_id.text_input("Mã tiêu chí (VD: N13)", max_chars=8).strip().upper()
            new_icon = c_icon.text_input("Biểu tượng", value="📌", max_chars=4).strip() or "📌"
            new_title = c_title.text_input("Tên nhóm tiêu chí").strip()
            new_desc = st.text_input("Mô tả ngắn").strip()
            new_qs_raw = st.text_area(
                "Danh sách câu hỏi (mỗi dòng 1 câu, thang điểm 1–5)",
                height=100,
                placeholder="Câu hỏi 1...\nCâu hỏi 2...",
            )
            new_tips_raw = st.text_area(
                "Danh sách gợi ý cải thiện học tập cho sinh viên (mỗi dòng 1 gợi ý)",
                height=90,
                placeholder="Gợi ý 1...\nGợi ý 2...",
            )
            submitted_new = st.form_submit_button("Tạo tiêu chí khảo sát")
            if submitted_new:
                qs_list = [line.strip() for line in new_qs_raw.splitlines() if line.strip()]
                tips_list = [line.strip() for line in new_tips_raw.splitlines() if line.strip()]
                existing_ids = {x["id"] for x in st.session_state.surveys}
                if not new_id or not new_title or not qs_list:
                    st.error("Vui lòng nhập đầy đủ Mã tiêu chí, Tên nhóm tiêu chí và ít nhất 1 câu hỏi.")
                elif new_id in existing_ids:
                    st.error(f"Mã tiêu chí '{new_id}' đã tồn tại. Hãy chọn mã khác.")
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
                    st.success(f"Đã tạo nhóm tiêu chí {new_title}.")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="gcs-card"><h3>🗑️ Danh sách tiêu chí hiện có & Xóa tiêu chí</h3>', unsafe_allow_html=True)
        current_surveys = st.session_state.surveys
        for item in current_surveys:
            col_info, col_act = st.columns([4, 1])
            with col_info:
                st.write(f"**{item['icon']} {item['title']}** — {len(item['qs'])} câu hỏi · {len(item['tips'])} gợi ý")
                st.caption(item["desc"])
            with col_act:
                if len(current_surveys) <= 1:
                    st.caption("Giữ tối thiểu 1")
                else:
                    if st.button("Xóa", key=f"del_survey_{item['id']}"):
                        st.session_state.surveys = [x for x in current_surveys if x["id"] != item["id"]]
                        save_surveys(st.session_state.surveys)
                        st.session_state.done.pop(item["id"], None)
                        if st.session_state.cur == item["id"]:
                            st.session_state.cur = None
                        st.toast(f"Đã xóa tiêu chí {item['id']}.", icon="🗑️")
                        st.rerun()
            st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    elif st.session_state.admin_section == "Dữ liệu sinh viên":
        st.markdown('<div class="gcs-card"><h3>🗂️ Quản lý dữ liệu sinh viên đã khảo sát</h3>', unsafe_allow_html=True)
        st.write(f"Tổng số lượt khảo sát đã ghi nhận: **{len(records)}**")

        filter_options = ["Tất cả"] + [f"{s['id']} - {s['title']}" for s in st.session_state.surveys]
        selected_filter = st.selectbox("Lọc theo nhóm tiêu chí", filter_options)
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
                        f"**{esc(rec.get('survey_title'))}** · "
                        f"Điểm: **{rec.get('score')}/5** · Khoa/Viện: **{esc(rec.get('dept', ''))}** · "
                        f"Chế độ: **{mode_lbl}** · {esc(rec.get('year', ''))}"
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


# ===== PHẦN 7: LUỒNG SINH VIÊN (GIAO DIỆN 2 CỘT XANH NAVY GIỐNG MẪU) =====
done = st.session_state.done
completed_count = len(done)
pct = (completed_count / len(surveys)) * 100 if surveys else 0.0
display_student = "Ẩn danh" if st.session_state.student_anon else st.session_state.student_alias
total_groups = len(surveys) + 1  # Bao gồm N1. Thông tin chung về khóa học
total_questions = sum(len(s["qs"]) for s in surveys)

col_hero, col_list = st.columns([1.25, 1])

with col_hero:
    st.markdown(
        f"""
        <div class="navy-hero">
            <div class="eyebrow">{esc(SUB_TAG)}</div>
            <h1>{esc(APP_NAME)}</h1>
            <p class="lead">Lắng nghe người học – Nâng cao chất lượng giảng dạy – Phát triển giáo dục bền vững.</p>
            <p class="sub">Ý kiến của bạn giúp giảng viên điều chỉnh cách dạy và giúp nhà trường cải tiến chương trình, điều kiện học tập qua từng học kỳ. (Chế độ: <b>{esc(display_student)}</b> · <b>{esc(st.session_state.student_dept)}</b>)</p>
            <div class="hero-stats">
                <div>
                    <div class="hero-stat-num">{total_groups}</div>
                    <div class="hero-stat-lbl">nhóm nội dung</div>
                </div>
                <div>
                    <div class="hero-stat-num">{total_questions}</div>
                    <div class="hero-stat-lbl">tiêu chí đánh giá</div>
                </div>
                <div>
                    <div class="hero-stat-num">5</div>
                    <div class="hero-stat-lbl">mức thang Likert</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("📘 Bắt đầu khảo sát", use_container_width=False):
        st.session_state.show_survey_cards = True
        if not st.session_state.cur and surveys:
            st.session_state.cur = surveys[0]["id"]
        st.rerun()

with col_list:
    st.markdown('<div class="navy-panel-hdr">Bộ tiêu chí khảo sát</div>', unsafe_allow_html=True)
    list_rows = [
        f'<div class="criteria-row"><span>1. Thông tin chung về khóa học ({esc(st.session_state.student_dept)})</span><span style="color:#0284C7;font-weight:700;">✓</span></div>'
    ]
    for s in surveys:
        status_mark = (
            f'<span style="color:#0D9488;font-weight:700;">{done[s["id"]]}/5</span>'
            if s["id"] in done
            else '<span style="color:#94A3B8;">Chưa làm</span>'
        )
        list_rows.append(f'<div class="criteria-row"><span>{esc(s["title"])}</span>{status_mark}</div>')
    st.markdown(f'<div class="criteria-list-card">{"".join(list_rows)}</div>', unsafe_allow_html=True)

st.markdown(
    f'<div class="prog-wrap"><div class="prog-fill" style="width:{pct:.0f}%"></div></div>'
    f'<div class="gcs-muted">Tiến độ hoàn thành: {completed_count}/{len(surveys)} nhóm tiêu chí đánh giá</div>',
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
                "dept": st.session_state.student_dept,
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
                    "dept": rec_item["dept"],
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

# Thẻ chọn từng nhóm tiêu chí khảo sát
st.markdown("### Chọn nhóm tiêu chí để thực hiện khảo sát")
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
                <div style="font-size:1.5rem;">{esc(s['icon'])}</div>
                <h3>{esc(s['title'])}</h3>
                <div class="gcs-muted">{esc(s['desc'])}</div>
                {score_txt}
            </div>
            """,
            unsafe_allow_html=True,
        )
        btn_label = "Làm lại" if s["id"] in done else "Khảo sát"
        if st.button(btn_label, key=f"open_{s['id']}", use_container_width=True):
            st.session_state.cur = s["id"]
            st.rerun()

# Kết quả & Gợi ý học tập
st.markdown("### Kết quả khảo sát & Gợi ý học tập của bạn")
if not done:
    st.markdown(
        '<div class="gcs-card"><p>Hãy hoàn thành ít nhất 1 nhóm tiêu chí phía trên để xem điểm đánh giá và nhận gợi ý cải thiện học tập phù hợp.</p></div>',
        unsafe_allow_html=True,
    )
else:
    lowest_id = sorted(done.keys(), key=lambda k: done[k])[0]
    lowest_survey = next(s for s in surveys if s["id"] == lowest_id)
    bars_html = []
    for s in surveys:
        if s["id"] in done:
            v = done[s["id"]]
            lbl, col = rank_criterion(v)
            bars_html.append(
                f'<div class="bar-row"><span>{esc(s["title"])}</span>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{v*20:.0f}%;background:{col};"></div></div>'
                f'<b>{v}/5 · {esc(lbl)}</b></div>'
            )
    tips_li = "".join(f"<li>{esc(t)}</li>" for t in lowest_survey["tips"])
    c_left, c_right = st.columns([1, 1.55])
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
