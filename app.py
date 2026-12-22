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

# ===== PHáº¦N 1: Cáº¤U HÃŒNH Há»† THá»NG =====
UNIT_NAME = "Äáº I Há»ŒC BÃCH KHOA HÃ€ Ná»˜I"
APP_NAME = "Kháº£o sÃ¡t cháº¥t lÆ°á»£ng giáº£ng dáº¡y"
SUB_TAG = "UNIVERSITY TEACHING QUALITY ASSESSMENT SYSTEM"
APP_URL = "https://khao-sat-chat-luong-giang-day-tamdo.streamlit.app"
SHEET_URL = "https://script.google.com/macros/s/AKfycbwbZF_WRJ_dRaRpAKyoCaGukqvxynzsK13xvJBpMNot1CAtkMFQjxKWyidQS-9JOa1bXg/exec"

SURVEYS_FILE = Path("surveys_data.json")
LOCAL_RECORDS_FILE = Path("survey_submissions_local.json")

DEFAULT_PASS_1 = "CHANGE_PASS_1_IN_SECRETS"
DEFAULT_PASS_2 = "CHANGE_PASS_2_IN_SECRETS"

DEPARTMENTS = ["SEEE", "SEM", "SME", "SOICT"]

# Báº£ng mÃ u xanh navy theo giao diá»‡n máº«u
BG = "#EEF3F9"
NAVY_DARK = "#0F2744"
NAVY_MED = "#1E467A"
BLUE_ACCENT = "#2563EB"
CYAN_ACCENT = "#06B6D4"
INK = "#0F2744"

DEFAULT_SURVEYS = [
    {
        "id": "N2",
        "icon": "ðŸ“‹",
        "title": "2. CÃ´ng tÃ¡c chuáº©n bá»‹ vÃ  tá»• chá»©c giáº£ng dáº¡y",
        "desc": "Äá» cÆ°Æ¡ng, káº¿ hoáº¡ch giáº£ng dáº¡y, Ä‘Ãºng giá», phÃ¢n bá»• thá»i lÆ°á»£ng",
        "qs": [
            "Äá» cÆ°Æ¡ng chi tiáº¿t vÃ  káº¿ hoáº¡ch giáº£ng dáº¡y Ä‘Æ°á»£c cÃ´ng bá»‘ rÃµ rÃ ng, Ä‘Ãºng tiáº¿n Ä‘á»™.",
            "Thá»i lÆ°á»£ng lÃ½ thuyáº¿t, tháº£o luáº­n vÃ  thá»±c hÃ nh Ä‘Æ°á»£c phÃ¢n bá»• há»£p lÃ½.",
            "Giáº£ng viÃªn lÃªn lá»›p Ä‘Ãºng giá» vÃ  duy trÃ¬ ná» náº¿p há»c táº­p hiá»‡u quáº£."
        ],
        "tips": [
            "Xem trÆ°á»›c Ä‘á» cÆ°Æ¡ng vÃ  má»¥c tiÃªu buá»•i há»c 15 phÃºt trÆ°á»›c khi lÃªn lá»›p.",
            "Láº­p báº£ng má»‘c thá»i gian Ã´n táº­p vÃ  ná»™p bÃ i theo tá»«ng tuáº§n.",
            "Chá»§ Ä‘á»™ng trao Ä‘á»•i sá»›m náº¿u gáº·p vÆ°á»›ng máº¯c vá» tiáº¿n Ä‘á»™ hoáº·c tÃ i liá»‡u."
        ],
    },
    {
        "id": "N3",
        "icon": "ðŸ“š",
        "title": "3. Ná»™i dung vÃ  cháº¥t lÆ°á»£ng kiáº¿n thá»©c",
        "desc": "TÃ­nh cáº­p nháº­t, logic, bÃ¡m sÃ¡t chuáº©n Ä‘áº§u ra",
        "qs": [
            "Ná»™i dung bÃ i giáº£ng cÃ³ cáº¥u trÃºc logic, rÃµ rÃ ng vÃ  dá»… há»‡ thá»‘ng hÃ³a.",
            "Kiáº¿n thá»©c cáº­p nháº­t, sÃ¡t vá»›i má»¥c tiÃªu vÃ  chuáº©n Ä‘áº§u ra cá»§a há»c pháº§n.",
            "CÃ¡c vÃ­ dá»¥ gáº¯n liá»n vá»›i thá»±c táº¿ giÃºp dá»… hiá»ƒu vÃ  dá»… váº­n dá»¥ng."
        ],
        "tips": [
            "TÃ³m táº¯t Ã½ chÃ­nh tá»«ng chÆ°Æ¡ng báº±ng sÆ¡ Ä‘á»“ tÆ° duy sau má»—i buá»•i há»c.",
            "Gáº¯n khÃ¡i niá»‡m lÃ½ thuyáº¿t vá»›i vÃ­ dá»¥ thá»±c táº¿ hoáº·c bÃ i táº­p tÃ¬nh huá»‘ng.",
            "RÃ  soÃ¡t láº¡i chuáº©n Ä‘áº§u ra há»c pháº§n Ä‘á»ƒ tá»± kiá»ƒm tra má»©c Ä‘á»™ náº¯m bÃ i."
        ],
    },
    {
        "id": "N4",
        "icon": "ðŸŽ¯",
        "title": "4. PhÆ°Æ¡ng phÃ¡p vÃ  ká»¹ nÄƒng sÆ° pháº¡m",
        "desc": "CÃ¡ch truyá»n Ä‘áº¡t, dáº«n dáº¯t, khÆ¡i gá»£i tÆ° duy",
        "qs": [
            "PhÆ°Æ¡ng phÃ¡p giáº£ng dáº¡y linh hoáº¡t, thu hÃºt vÃ  dá»… tiáº¿p thu.",
            "Giáº£ng viÃªn Ä‘áº·t cÃ¢u há»i gá»£i má»Ÿ giÃºp sinh viÃªn chá»§ Ä‘á»™ng suy nghÄ©.",
            "Nhá»‹p Ä‘á»™ giáº£ng bÃ i phÃ¹ há»£p, nháº¥n máº¡nh Ä‘Æ°á»£c cÃ¡c trá»ng tÃ¢m khÃ³."
        ],
        "tips": [
            "Ghi chÃº riÃªng nhá»¯ng Ã½ giáº£ng viÃªn nháº¥n máº¡nh hoáº·c Ä‘áº·t cÃ¢u há»i gá»£i má»Ÿ.",
            "Tá»± giáº£i thÃ­ch láº¡i má»™t khÃ¡i niá»‡m khÃ³ báº±ng ngÃ´n ngá»¯ cá»§a chÃ­nh báº¡n.",
            "Tháº£o luáº­n nhÃ³m nhá» Ä‘á»ƒ so sÃ¡nh cÃ¡ch tiáº¿p cáº­n vÃ  giáº£i quyáº¿t váº¥n Ä‘á»."
        ],
    },
    {
        "id": "N5",
        "icon": "ðŸ§ ",
        "title": "5. NÄƒng lá»±c chuyÃªn mÃ´n vÃ  truyá»n Ä‘áº¡t",
        "desc": "Am hiá»ƒu chuyÃªn mÃ´n sÃ¢u, diá»…n Ä‘áº¡t máº¡ch láº¡c",
        "qs": [
            "Giáº£ng viÃªn thá»ƒ hiá»‡n ná»n táº£ng chuyÃªn mÃ´n vá»¯ng vÃ ng vÃ  cáº­p nháº­t.",
            "Diá»…n Ä‘áº¡t máº¡ch láº¡c, chÃ­nh xÃ¡c cÃ¡c thuáº­t ngá»¯ vÃ  nguyÃªn lÃ½ chuyÃªn ngÃ nh.",
            "LiÃªn káº¿t tá»‘t kiáº¿n thá»©c mÃ´n há»c vá»›i cÃ¡c mÃ´n liÃªn quan."
        ],
        "tips": [
            "Láº­p sá»• tay thuáº­t ngá»¯ vÃ  cÃ´ng thá»©c/nguyÃªn lÃ½ cá»‘t lÃµi cá»§a mÃ´n há»c.",
            "Xem láº¡i kiáº¿n thá»©c ná»n táº£ng cá»§a mÃ´n tiÃªn quyáº¿t khi gáº·p pháº§n nÃ¢ng cao.",
            "TÃ¬m Ä‘á»c thÃªm tÃ i liá»‡u tham kháº£o Ä‘Æ°á»£c giáº£ng viÃªn giá»›i thiá»‡u."
        ],
    },
    {
        "id": "N6",
        "icon": "ðŸ’¬",
        "title": "6. TÆ°Æ¡ng tÃ¡c vÃ  há»— trá»£ ngÆ°á»i há»c",
        "desc": "Láº¯ng nghe, giáº£i Ä‘Ã¡p tháº¯c máº¯c, há»— trá»£ há»c táº­p",
        "qs": [
            "Giáº£ng viÃªn cá»Ÿi má»Ÿ, láº¯ng nghe vÃ  giáº£i Ä‘Ã¡p rÃµ rÃ ng cÃ¢u há»i cá»§a sinh viÃªn.",
            "Khuyáº¿n khÃ­ch sinh viÃªn phÃ¡t biá»ƒu, pháº£n biá»‡n vÃ  Ä‘Ã³ng gÃ³p Ã½ kiáº¿n.",
            "CÃ³ kÃªnh há»— trá»£ vÃ  Ä‘á»‹nh hÆ°á»›ng phÆ°Æ¡ng phÃ¡p há»c táº­p ká»‹p thá»i."
        ],
        "tips": [
            "Chuáº©n bá»‹ sáºµn cÃ¢u há»i cá»¥ thá»ƒ trÆ°á»›c giá» há»c hoáº·c giá» giáº£i Ä‘Ã¡p.",
            "Máº¡nh dáº¡n phÃ¡t biá»ƒu hoáº·c Ä‘áº·t cÃ¢u há»i khi chÆ°a rÃµ má»™t bÆ°á»›c láº­p luáº­n.",
            "Táº­n dá»¥ng giá» trao Ä‘á»•i vá»›i giáº£ng viÃªn Ä‘á»ƒ gá»¡ rá»‘i cÃ¡c pháº§n bÃ i táº­p khÃ³."
        ],
    },
    {
        "id": "N7",
        "icon": "ðŸ“",
        "title": "7. Kiá»ƒm tra, Ä‘Ã¡nh giÃ¡ vÃ  pháº£n há»“i",
        "desc": "CÃ´ng báº±ng, minh báº¡ch, pháº£n há»“i ká»‹p thá»i",
        "qs": [
            "HÃ¬nh thá»©c vÃ  ná»™i dung kiá»ƒm tra pháº£n Ã¡nh Ä‘Ãºng chuáº©n Ä‘áº§u ra mÃ´n há»c.",
            "TiÃªu chÃ­ Ä‘Ã¡nh giÃ¡ vÃ  cho Ä‘iá»ƒm rÃµ rÃ ng, cÃ´ng báº±ng, minh báº¡ch.",
            "Káº¿t quáº£ vÃ  nháº­n xÃ©t bÃ i kiá»ƒm tra Ä‘Æ°á»£c pháº£n há»“i ká»‹p thá»i Ä‘á»ƒ rÃºt kinh nghiá»‡m."
        ],
        "tips": [
            "PhÃ¢n tÃ­ch lá»—i sai sau má»—i bÃ i kiá»ƒm tra Ä‘á»ƒ trÃ¡nh láº·p láº¡i á»Ÿ ká»³ sau.",
            "Äá»‘i chiáº¿u bÃ i lÃ m vá»›i thang Ä‘iá»ƒm/rubric Ä‘á»ƒ hiá»ƒu rÃµ yÃªu cáº§u Ä‘áº¡t Ä‘iá»ƒm cao.",
            "Luyá»‡n Ä‘á» hoáº·c bÃ i táº­p máº«u cÃ³ cáº¥u trÃºc tÆ°Æ¡ng tá»± chuáº©n Ä‘áº§u ra."
        ],
    },
    {
        "id": "N8",
        "icon": "ðŸ’»",
        "title": "8. á»¨ng dá»¥ng cÃ´ng nghá»‡ vÃ  há»c liá»‡u sá»‘",
        "desc": "LMS, slide, tÃ i liá»‡u sá»‘, cÃ´ng cá»¥ há»— trá»£",
        "qs": [
            "Há»c liá»‡u sá»‘, slide vÃ  tÃ i liá»‡u tham kháº£o Ä‘Æ°á»£c cung cáº¥p Ä‘áº§y Ä‘á»§, dá»… truy cáº­p.",
            "Viá»‡c sá»­ dá»¥ng ná»n táº£ng há»c táº­p trá»±c tuyáº¿n/cÃ´ng cá»¥ sá»‘ há»— trá»£ há»c táº­p hiá»‡u quáº£.",
            "CÃ¡c cÃ´ng cá»¥ trá»±c quan giÃºp minh há»a rÃµ rÃ ng ná»™i dung bÃ i há»c."
        ],
        "tips": [
            "Táº£i vÃ  sáº¯p xáº¿p slide, tÃ i liá»‡u sá»‘ theo tá»«ng tuáº§n ngay tá»« Ä‘áº§u ká»³.",
            "Sá»­ dá»¥ng hiá»‡u quáº£ cÃ¡c cÃ´ng cá»¥ mÃ´ phá»ng, ghi chÃº sá»‘ hoáº·c ná»n táº£ng LMS.",
            "Kiá»ƒm tra thÃ´ng bÃ¡o trÃªn há»‡ thá»‘ng há»c táº­p trá»±c tuyáº¿n thÆ°á»ng xuyÃªn."
        ],
    },
    {
        "id": "N9",
        "icon": "ðŸ«",
        "title": "9. MÃ´i trÆ°á»ng vÃ  Ä‘iá»u kiá»‡n há»c táº­p",
        "desc": "PhÃ²ng há»c, thiáº¿t bá»‹, khÃ´ng gian há»c táº­p",
        "qs": [
            "KhÃ´ng gian phÃ²ng há»c thoÃ¡ng mÃ¡t, Ä‘á»§ Ã¡nh sÃ¡ng vÃ  thuáº­n tiá»‡n há»c táº­p.",
            "Thiáº¿t bá»‹ trÃ¬nh chiáº¿u, Ã¢m thanh vÃ  háº¡ táº§ng há»— trá»£ hoáº¡t Ä‘á»™ng á»•n Ä‘á»‹nh.",
            "MÃ´i trÆ°á»ng lá»›p há»c thÃ¢n thiá»‡n, tÃ´n trá»ng vÃ  thÃºc Ä‘áº©y tinh tháº§n há»c táº­p."
        ],
        "tips": [
            "Chá»n vá»‹ trÃ­ ngá»“i phÃ¹ há»£p Ä‘á»ƒ quan sÃ¡t rÃµ báº£ng/slide vÃ  trao Ä‘á»•i nhÃ³m.",
            "BÃ¡o sá»›m cho ban cÃ¡n sá»± lá»›p hoáº·c giáº£ng viÃªn náº¿u thiáº¿t bá»‹ lá»›p gáº·p sá»± cá»‘.",
            "Giá»¯ gÃ¬n khÃ´ng gian há»c táº­p chung gá»n gÃ ng, táº­p trung."
        ],
    },
    {
        "id": "N10",
        "icon": "ðŸ“ˆ",
        "title": "10. Káº¿t quáº£ vÃ  hiá»‡u quáº£ há»c táº­p",
        "desc": "Má»©c Ä‘á»™ tiáº¿p thu, ká»¹ nÄƒng hÃ¬nh thÃ nh sau mÃ´n há»c",
        "qs": [
            "TÃ´i náº¯m Ä‘Æ°á»£c kiáº¿n thá»©c cá»‘t lÃµi cá»§a há»c pháº§n sau quÃ¡ trÃ¬nh há»c táº­p.",
            "Ká»¹ nÄƒng phÃ¢n tÃ­ch, lÃ m viá»‡c nhÃ³m hoáº·c thá»±c hÃ nh Ä‘Æ°á»£c cáº£i thiá»‡n rÃµ rá»‡t.",
            "Tá»± tin hÆ¡n khi Ã¡p dá»¥ng kiáº¿n thá»©c mÃ´n há»c vÃ o bÃ i táº­p hoáº·c dá»± Ã¡n."
        ],
        "tips": [
            "Tá»± Ä‘Ã¡nh giÃ¡ láº¡i cÃ¡c má»¥c tiÃªu cÃ¡ nhÃ¢n Ä‘áº·t ra á»Ÿ Ä‘áº§u há»c pháº§n.",
            "Tá»•ng há»£p cÃ¡c ká»¹ nÄƒng Ä‘Ã£ rÃ¨n luyá»‡n Ä‘Æ°á»£c vÃ o há»“ sÆ¡/ghi chÃº há»c táº­p.",
            "Ãp dá»¥ng kiáº¿n thá»©c mÃ´n há»c vÃ o bÃ i táº­p lá»›n hoáº·c Ä‘á»“ Ã¡n thá»±c táº¿."
        ],
    },
    {
        "id": "N11",
        "icon": "ðŸ¤",
        "title": "11. Äáº¡o Ä‘á»©c nghá» nghiá»‡p vÃ  vÄƒn hÃ³a giÃ¡o dá»¥c",
        "desc": "TÃ¡c phong chuáº©n má»±c, tÃ´n trá»ng ngÆ°á»i há»c, cÃ´ng tÃ¢m",
        "qs": [
            "Giáº£ng viÃªn cÃ³ tÃ¡c phong sÆ° pháº¡m chuáº©n má»±c vÃ  á»©ng xá»­ tÃ´n trá»ng sinh viÃªn.",
            "ThÃ¡i Ä‘á»™ lÃ m viá»‡c táº­n tÃ¢m, khÃ¡ch quan vÃ  cÃ´ng tÃ¢m trong giáº£ng dáº¡y.",
            "Lan tá»a vÄƒn hÃ³a há»c táº­p tÃ­ch cá»±c, liÃªm chÃ­nh vÃ  há»£p tÃ¡c."
        ],
        "tips": [
            "Duy trÃ¬ thÃ¡i Ä‘á»™ tÃ´n trá»ng, cáº§u thá»‹ vÃ  liÃªm chÃ­nh trong há»c táº­p, kiá»ƒm tra.",
            "Há»c há»i cÃ¡ch lÃ m viá»‡c khoa há»c, chuáº©n má»±c tá»« mÃ´i trÆ°á»ng há»c táº­p.",
            "GÃ³p pháº§n xÃ¢y dá»±ng vÄƒn hÃ³a trao Ä‘á»•i vÄƒn minh trong lá»›p há»c."
        ],
    },
    {
        "id": "N12",
        "icon": "â­",
        "title": "12. ÄÃ¡nh giÃ¡ tá»•ng thá»ƒ vÃ  má»©c Ä‘á»™ hÃ i lÃ²ng",
        "desc": "Má»©c Ä‘á»™ hÃ i lÃ²ng chung vÃ  Ä‘á» xuáº¥t cáº£i thiá»‡n",
        "qs": [
            "TÃ´i hÃ i lÃ²ng vá»›i cháº¥t lÆ°á»£ng giáº£ng dáº¡y tá»•ng thá»ƒ cá»§a há»c pháº§n nÃ y.",
            "Há»c pháº§n Ä‘Ã¡p á»©ng ká»³ vá»ng há»c táº­p cá»§a báº£n thÃ¢n.",
            "TÃ´i sáºµn sÃ ng giá»›i thiá»‡u há»c pháº§n/phÆ°Æ¡ng phÃ¡p há»c táº­p nÃ y cho báº¡n há»c."
        ],
        "tips": [
            "Ghi láº¡i 1â€“2 Ä‘iá»ƒm báº¡n tháº¥y hiá»‡u quáº£ nháº¥t Ä‘á»ƒ duy trÃ¬ cho cÃ¡c mÃ´n tiáº¿p theo.",
            "Äá» xuáº¥t gÃ³p Ã½ xÃ¢y dá»±ng cá»¥ thá»ƒ Ä‘á»ƒ cáº£i thiá»‡n cháº¥t lÆ°á»£ng há»c pháº§n.",
            "XÃ¢y dá»±ng káº¿ hoáº¡ch duy trÃ¬ nhá»‹p há»c á»•n Ä‘á»‹nh cho giai Ä‘oáº¡n káº¿ tiáº¿p."
        ],
    },
]

# ===== PHáº¦N 2: Cáº¤U HÃŒNH TRANG & CSS XANH NAVY =====
st.set_page_config(page_title=APP_NAME, page_icon="ðŸŽ“", layout="wide")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {{
        font-family: 'Be Vietnam Pro', system-ui, sans-serif !important;
        background-color: {BG} !important;
        color: {INK} !important;
    }}
    /* Thanh Ä‘iá»u hÆ°á»›ng trÃ¡i xanh navy Ä‘áº­m */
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
    /* Sá»­a lá»—i nÃºt tráº¯ng trÃªn sidebar: ná»n xanh nháº¡t/tráº¯ng nhÆ°ng chá»¯ xanh navy Ä‘áº­m rÃµ nÃ©t */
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
    /* Ã” nháº­p liá»‡u trong sidebar giá»¯ chá»¯ tá»‘i trÃªn ná»n tráº¯ng */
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
    /* Banner chÃ­nh xanh navy Ä‘áº­m */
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
    /* Tháº» tiÃªu Ä‘á» cá»™t pháº£i mÃ u xanh navy */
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
    /* NÃºt báº¥m chÃ­nh trong trang mÃ u xanh dÆ°Æ¡ng/navy */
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


# ===== PHáº¦N 3: HÃ€M LÆ¯U TRá»® & Xá»¬ LÃ Dá»® LIá»†U =====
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
                                "icon": str(item.get("icon") or "ðŸ“").strip(),
                                "title": str(item["title"]).strip(),
                                "desc": str(item.get("desc") or "").strip(),
                                "qs": [str(q).strip() for q in item["qs"] if str(q).strip()],
                                "tips": [str(t).strip() for t in (item.get("tips") or []) if str(t).strip()]
                                or ["Ã”n láº¡i kiáº¿n thá»©c trá»ng tÃ¢m vÃ  trao Ä‘á»•i thÃªm vá»›i giáº£ng viÃªn."],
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


def render_qr_card(target_url: str, title: str = "ðŸ“± MÃ£ QR chia sáº» kháº£o sÃ¡t", key_suffix: str = "default"):
    qr_url = get_qr_image_url(target_url, size=220)
    st.markdown(f'<div class="gcs-card"><h3>{esc(title)}</h3>', unsafe_allow_html=True)
    c_qr, c_info = st.columns([1, 1.8])
    with c_qr:
        st.markdown('<div class="qr-box">', unsafe_allow_html=True)
        st.image(qr_url, width=165, caption="QuÃ©t Ä‘á»ƒ má»Ÿ kháº£o sÃ¡t")
        st.markdown("</div>", unsafe_allow_html=True)
    with c_info:
        st.write("Sinh viÃªn cÃ³ thá»ƒ quÃ©t mÃ£ QR báº±ng camera Ä‘iá»‡n thoáº¡i Ä‘á»ƒ truy cáº­p nhanh:")
        st.code(target_url, language=None)
    st.markdown("</div>", unsafe_allow_html=True)


def rank_criterion(avg: float) -> tuple[str, str]:
    if avg >= 4.50:
        return "Xuáº¥t sáº¯c", "#0D9488"
    if avg >= 4.20:
        return "Tá»‘t", "#0284C7"
    if avg >= 3.40:
        return "KhÃ¡", "#06B6D4"
    if avg >= 2.60:
        return "Trung bÃ¬nh", "#D97706"
    return "Cáº§n cáº£i thiá»‡n", "#DC2626"


def build_dept_comparison_svg(records: list[dict], surveys_list: list[dict], depts: list[str]) -> str:
    if not surveys_list or not depts:
        return "<div class='gcs-muted'>ChÆ°a Ä‘á»§ dá»¯ liá»‡u Ä‘á»ƒ so sÃ¡nh theo khoa/viá»‡n.</div>"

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
        return "<div class='gcs-muted'>Cáº§n Ã­t nháº¥t 3 nhÃ³m tiÃªu chÃ­ Ä‘á»ƒ váº½ biá»ƒu Ä‘á»“ radar.</div>"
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
    lines = ["# BÃO CÃO & Gá»¢I Ã Cáº¢I THIá»†N Há»ŒC Táº¬P", ""]
    for s in surveys_list:
        if s["id"] in done_map:
            lines.append(f"- **{s['title']}**: {done_map[s['id']]}/5")
    for sid in ordered[:2]:
        s = next((x for x in surveys_list if x["id"] == sid), None)
        if s:
            lines.extend(["", f"## Trá»ng tÃ¢m gá»£i Ã½: {s['title']}"])
            for idx, tip in enumerate(s["tips"], 1):
                lines.append(f"- BÆ°á»›c {idx}: {tip}")
    return "\n".join(lines) + "\n"


def records_to_csv(records: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Thá»i gian (UTC)", "Cháº¿ Ä‘á»™", "NgÆ°á»i lÃ m", "Khoa/Viá»‡n", "NÄƒm há»c", "MÃ£ tiÃªu chÃ­", "TÃªn tiÃªu chÃ­", "Äiá»ƒm TB", "Chi tiáº¿t cÃ¢u tráº£ lá»i"])
    for rec in records:
        writer.writerow(
            [
                rec.get("id", ""),
                rec.get("time", ""),
                "áº¨n danh" if rec.get("anonymous", True) else "CÃ³ danh xÆ°ng",
                rec.get("display_name", "áº¨n danh"),
                rec.get("dept", ""),
                rec.get("year", ""),
                rec.get("survey_id", ""),
                rec.get("survey_title", ""),
                rec.get("score", ""),
                ", ".join(str(x) for x in rec.get("answers", [])),
            ]
        )
    return buf.getvalue()


# ===== PHáº¦N 4: KHá»žI Táº O SESSION STATE =====
if "surveys" not in st.session_state:
    st.session_state.surveys = load_surveys()
if "records" not in st.session_state:
    st.session_state.records = load_local_records()
if "role" not in st.session_state:
    st.session_state.role = "student"
if "student_anon" not in st.session_state:
    st.session_state.student_anon = True
if "student_alias" not in st.session_state:
    st.session_state.student_alias = "áº¨n danh"
if "student_dept" not in st.session_state:
    st.session_state.student_dept = DEPARTMENTS[0]
if "student_year" not in st.session_state:
    st.session_state.student_year = "NÄƒm 1"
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

# ===== PHáº¦N 5: THANH ÄIá»€U HÆ¯á»šNG XANH NAVY BÃŠN TRÃI =====
with st.sidebar:
    st.markdown(f"### ðŸŽ“ {esc(UNIT_NAME)}")
    st.markdown(f"**{esc(APP_NAME)}**")

    if st.session_state.role == "student":
        st.caption(f"Tráº¡ng thÃ¡i: {'áº¨n danh' if st.session_state.student_anon else st.session_state.student_alias} Â· {st.session_state.student_year}")
        st.divider()
        anon_choice = st.checkbox("LÃ m kháº£o sÃ¡t áº©n danh", value=st.session_state.student_anon)
        st.session_state.student_anon = anon_choice
        if anon_choice:
            st.session_state.student_alias = "áº¨n danh"
        else:
            st.session_state.student_alias = st.text_input(
                "Biá»‡t danh (khÃ´ng báº¯t buá»™c)", value=st.session_state.student_alias
            ).strip() or "áº¨n danh"
        st.session_state.student_dept = st.selectbox(
            "1. Khoa / Viá»‡n (N1)",
            DEPARTMENTS,
            index=DEPARTMENTS.index(st.session_state.student_dept) if st.session_state.student_dept in DEPARTMENTS else 0,
        )
        st.session_state.student_year = st.selectbox(
            "KhÃ³a / NÄƒm há»c",
            ["NÄƒm 1", "NÄƒm 2", "NÄƒm 3", "NÄƒm 4", "NÄƒm 5+"],
            index=["NÄƒm 1", "NÄƒm 2", "NÄƒm 3", "NÄƒm 4", "NÄƒm 5+"].index(st.session_state.student_year),
        )
        st.divider()
        if st.button("ðŸŽ“ Kháº£o sÃ¡t (Sinh viÃªn)", use_container_width=True):
            st.session_state.role = "student"
            st.rerun()
        if st.button("ðŸ” Cá»•ng NhÃ  quáº£n lÃ½", use_container_width=True):
            st.session_state.role = "admin"
            st.rerun()
    else:
        st.caption("Vai trÃ²: NhÃ  quáº£n lÃ½")
        st.divider()
        if st.session_state.admin_step == 3:
            nav_items = [
                ("Dashboard", "ðŸ“Š Dashboard"),
                ("Quáº£n lÃ½ kháº£o sÃ¡t", "ðŸ“ Quáº£n lÃ½ kháº£o sÃ¡t"),
                ("Dá»¯ liá»‡u sinh viÃªn", "ðŸ—‚ï¸ Dá»¯ liá»‡u sinh viÃªn"),
            ]
            for sec_key, sec_lbl in nav_items:
                if st.button(sec_lbl, key=f"nav_{sec_key}", use_container_width=True):
                    st.session_state.admin_section = sec_key
                    st.rerun()
            st.divider()
            if st.button("ðŸšª ÄÄƒng xuáº¥t quáº£n lÃ½", use_container_width=True):
                st.session_state.admin_step = 1
                st.session_state.admin_pass1_ok = False
                st.rerun()
        else:
            st.caption(f"Tiáº¿n Ä‘á»™ xÃ¡c thá»±c: Lá»›p {st.session_state.admin_step}/2")
        if st.button("ðŸŽ“ Vá» trang Sinh viÃªn", use_container_width=True):
            st.session_state.role = "student"
            st.rerun()


# ===== PHáº¦N 6: LUá»’NG NHÃ€ QUáº¢N LÃ (XÃC THá»°C 2 Lá»šP + DASHBOARD + Táº O/XÃ“A + Dá»® LIá»†U) =====
if st.session_state.role == "admin":
    pass1_expected, pass2_expected = get_admin_credentials()
    if pass1_expected == DEFAULT_PASS_1:
        pass1_expected = "Giang xinh gai"
    if pass2_expected == DEFAULT_PASS_2:
        pass2_expected = "Giang dang yeu"

    if st.session_state.admin_step < 3:
        st.markdown('<div class="gcs-card"><h2>ðŸ” Cá»•ng NhÃ  quáº£n lÃ½ (XÃ¡c thá»±c 2 lá»›p)</h2>', unsafe_allow_html=True)
        if not st.session_state.admin_pass1_ok:
            st.markdown("### Lá»›p 1/2: Nháº­p máº­t kháº©u quáº£n lÃ½ chÃ­nh")
            with st.form("admin_layer_1"):
                p1_input = st.text_input("Máº­t kháº©u lá»›p 1", type="password")
                ok1 = st.form_submit_button("XÃ¡c nháº­n Lá»›p 1")
                if ok1:
                    if p1_input == pass1_expected:
                        st.session_state.admin_pass1_ok = True
                        st.session_state.admin_step = 2
                        st.rerun()
                    else:
                        st.error("Máº­t kháº©u Lá»›p 1 khÃ´ng chÃ­nh xÃ¡c.")
        else:
            st.info("ÄÃ£ qua Lá»›p 1/2. Vui lÃ²ng nháº­p máº­t kháº©u/mÃ£ xÃ¡c thá»±c Lá»›p 2 Ä‘á»ƒ má»Ÿ quyá»n quáº£n trá»‹.")
            with st.form("admin_layer_2"):
                p2_input = st.text_input("Máº­t kháº©u / MÃ£ xÃ¡c thá»±c lá»›p 2", type="password")
                c_ok2, c_back1 = st.columns(2)
                ok2 = c_ok2.form_submit_button("HoÃ n táº¥t Ä‘Äƒng nháº­p 2 lá»›p")
                back1 = c_back1.form_submit_button("Quay láº¡i Lá»›p 1")
                if ok2:
                    if p2_input == pass2_expected:
                        st.session_state.admin_step = 3
                        st.rerun()
                    else:
                        st.error("Máº­t kháº©u / MÃ£ xÃ¡c thá»±c Lá»›p 2 khÃ´ng chÃ­nh xÃ¡c.")
                elif back1:
                    st.session_state.admin_pass1_ok = False
                    st.session_state.admin_step = 1
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        st.stop()

    records = st.session_state.records

    if st.session_state.admin_section == "Dashboard":
        st.markdown(
            '<div class="gcs-card"><h3>So sÃ¡nh káº¿t quáº£ giá»¯a cÃ¡c khoa / viá»‡n</h3>'
            '<div class="gcs-muted">Äiá»ƒm trung bÃ¬nh tá»«ng nhÃ³m tiÃªu chÃ­ theo khoa/viá»‡n</div>'
            f'{build_dept_comparison_svg(records, st.session_state.surveys, DEPARTMENTS)}</div>',
            unsafe_allow_html=True,
        )

        c_likert, c_rank = st.columns([1, 1.45])
        with c_likert:
            st.markdown(
                '<div class="gcs-card"><h3>PhÃ¢n bá»‘ lá»±a chá»n theo má»©c Likert</h3>'
                '<div class="gcs-muted">Tá»· lá»‡ % trÃªn tá»•ng sá»‘ cÃ¢u tráº£ lá»i cÃ³ Ä‘iá»ƒm</div>'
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
                    lbl, col = "ChÆ°a cÃ³ dá»¯ liá»‡u", "#94A3B8"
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
                "<th style='text-align:left;padding:6px;'>NhÃ³m tiÃªu chÃ­</th>"
                "<th style='text-align:right;padding:6px;'>Äiá»ƒm TB</th>"
                "<th style='text-align:right;padding:6px;'>Xáº¿p loáº¡i</th>"
                "</tr></thead>"
                f"<tbody>{''.join(rows_html)}</tbody></table>"
            )
            st.markdown(
                '<div class="gcs-card"><h3>Xáº¿p loáº¡i má»©c Ä‘á»™ Ä‘áº¡t Ä‘Æ°á»£c cá»§a cÃ¡c tiÃªu chÃ­</h3>'
                '<div class="gcs-muted">Quy Æ°á»›c phÃ¢n loáº¡i tham kháº£o do nhÃ  trÆ°á»ng cáº¥u hÃ¬nh</div>'
                f"{table_html}</div>",
                unsafe_allow_html=True,
            )

    elif st.session_state.admin_section == "Quáº£n lÃ½ kháº£o sÃ¡t":
        st.markdown('<div class="gcs-card"><h3>âž• Táº¡o nhÃ³m tiÃªu chÃ­ kháº£o sÃ¡t má»›i</h3>', unsafe_allow_html=True)
        with st.form("create_survey_form", clear_on_submit=True):
            c_id, c_icon, c_title = st.columns([1, 1, 3])
            new_id = c_id.text_input("MÃ£ tiÃªu chÃ­ (VD: N13)", max_chars=8).strip().upper()
            new_icon = c_icon.text_input("Biá»ƒu tÆ°á»£ng", value="ðŸ“Œ", max_chars=4).strip() or "ðŸ“Œ"
            new_title = c_title.text_input("TÃªn nhÃ³m tiÃªu chÃ­").strip()
            new_desc = st.text_input("MÃ´ táº£ ngáº¯n").strip()
            new_qs_raw = st.text_area(
                "Danh sÃ¡ch cÃ¢u há»i (má»—i dÃ²ng 1 cÃ¢u, thang Ä‘iá»ƒm 1â€“5)",
                height=100,
                placeholder="CÃ¢u há»i 1...\nCÃ¢u há»i 2...",
            )
            new_tips_raw = st.text_area(
                "Danh sÃ¡ch gá»£i Ã½ cáº£i thiá»‡n há»c táº­p cho sinh viÃªn (má»—i dÃ²ng 1 gá»£i Ã½)",
                height=90,
                placeholder="Gá»£i Ã½ 1...\nGá»£i Ã½ 2...",
            )
            submitted_new = st.form_submit_button("Táº¡o tiÃªu chÃ­ kháº£o sÃ¡t")
            if submitted_new:
                qs_list = [line.strip() for line in new_qs_raw.splitlines() if line.strip()]
                tips_list = [line.strip() for line in new_tips_raw.splitlines() if line.strip()]
                existing_ids = {x["id"] for x in st.session_state.surveys}
                if not new_id or not new_title or not qs_list:
                    st.error("Vui lÃ²ng nháº­p Ä‘áº§y Ä‘á»§ MÃ£ tiÃªu chÃ­, TÃªn nhÃ³m tiÃªu chÃ­ vÃ  Ã­t nháº¥t 1 cÃ¢u há»i.")
                elif new_id in existing_ids:
                    st.error(f"MÃ£ tiÃªu chÃ­ '{new_id}' Ä‘Ã£ tá»“n táº¡i. HÃ£y chá»n mÃ£ khÃ¡c.")
                else:
                    new_survey = {
                        "id": new_id,
                        "icon": new_icon,
                        "title": new_title,
                        "desc": new_desc or "NhÃ³m tiÃªu chÃ­ kháº£o sÃ¡t má»›i",
                        "qs": qs_list,
                        "tips": tips_list or ["Chá»§ Ä‘á»™ng Ã´n táº­p vÃ  trao Ä‘á»•i vá»›i giáº£ng viÃªn Ä‘á»ƒ cáº£i thiá»‡n."],
                    }
                    st.session_state.surveys.append(new_survey)
                    save_surveys(st.session_state.surveys)
                    st.success(f"ÄÃ£ táº¡o nhÃ³m tiÃªu chÃ­ {new_title}.")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="gcs-card"><h3>ðŸ—‘ï¸ Danh sÃ¡ch tiÃªu chÃ­ hiá»‡n cÃ³ & XÃ³a tiÃªu chÃ­</h3>', unsafe_allow_html=True)
        current_surveys = st.session_state.surveys
        for item in current_surveys:
            col_info, col_act = st.columns([4, 1])
            with col_info:
                st.write(f"**{item['icon']} {item['title']}** â€” {len(item['qs'])} cÃ¢u há»i Â· {len(item['tips'])} gá»£i Ã½")
                st.caption(item["desc"])
            with col_act:
                if len(current_surveys) <= 1:
                    st.caption("Giá»¯ tá»‘i thiá»ƒu 1")
                else:
                    if st.button("XÃ³a", key=f"del_survey_{item['id']}"):
                        st.session_state.surveys = [x for x in current_surveys if x["id"] != item["id"]]
                        save_surveys(st.session_state.surveys)
                        st.session_state.done.pop(item["id"], None)
                        if st.session_state.cur == item["id"]:
                            st.session_state.cur = None
                        st.toast(f"ÄÃ£ xÃ³a tiÃªu chÃ­ {item['id']}.", icon="ðŸ—‘ï¸")
                        st.rerun()
            st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    elif st.session_state.admin_section == "Dá»¯ liá»‡u sinh viÃªn":
        st.markdown('<div class="gcs-card"><h3>ðŸ—‚ï¸ Quáº£n lÃ½ dá»¯ liá»‡u sinh viÃªn Ä‘Ã£ kháº£o sÃ¡t</h3>', unsafe_allow_html=True)
        st.write(f"Tá»•ng sá»‘ lÆ°á»£t kháº£o sÃ¡t Ä‘Ã£ ghi nháº­n: **{len(records)}**")

        filter_options = ["Táº¥t cáº£"] + [f"{s['id']} - {s['title']}" for s in st.session_state.surveys]
        selected_filter = st.selectbox("Lá»c theo nhÃ³m tiÃªu chÃ­", filter_options)
        if selected_filter == "Táº¥t cáº£":
            filtered_records = list(reversed(records))
        else:
            fid = selected_filter.split(" - ", 1)[0].strip()
            filtered_records = [r for r in reversed(records) if r.get("survey_id") == fid]

        c_exp, c_clr = st.columns([1.5, 1])
        with c_exp:
            st.download_button(
                label="â¬‡ï¸ Xuáº¥t dá»¯ liá»‡u sinh viÃªn (.csv)",
                data=records_to_csv(filtered_records),
                file_name="du_lieu_khao_sat_sinh_vien.csv",
                mime="text/csv",
            )
        with c_clr:
            if records and st.button("ðŸ§¹ XÃ³a toÃ n bá»™ dá»¯ liá»‡u"):
                st.session_state.records = []
                save_local_records([])
                st.toast("ÄÃ£ xÃ³a toÃ n bá»™ dá»¯ liá»‡u kháº£o sÃ¡t.", icon="ðŸ§¹")
                st.rerun()

        if not filtered_records:
            st.info("ChÆ°a cÃ³ dá»¯ liá»‡u kháº£o sÃ¡t nÃ o phÃ¹ há»£p vá»›i bá»™ lá»c.")
        else:
            for rec in filtered_records:
                rec_id = rec.get("id", "")
                c_txt, c_del = st.columns([5, 1])
                with c_txt:
                    mode_lbl = "áº¨n danh" if rec.get("anonymous", True) else esc(rec.get("display_name", "áº¨n danh"))
                    st.write(
                        f"**{esc(rec.get('survey_title'))}** Â· "
                        f"Äiá»ƒm: **{rec.get('score')}/5** Â· Khoa/Viá»‡n: **{esc(rec.get('dept', ''))}** Â· "
                        f"Cháº¿ Ä‘á»™: **{mode_lbl}** Â· {esc(rec.get('year', ''))}"
                    )
                    st.caption(
                        f"Thá»i gian: {rec.get('time', '')} Â· Äiá»ƒm tá»«ng cÃ¢u: {', '.join(str(x) for x in rec.get('answers', []))}"
                    )
                with c_del:
                    if st.button("XÃ³a dÃ²ng", key=f"del_rec_{rec_id}"):
                        st.session_state.records = [x for x in st.session_state.records if x.get("id") != rec_id]
                        save_local_records(st.session_state.records)
                        st.rerun()
                st.divider()
        st.markdown("</div>", unsafe_allow_html=True)

    render_qr_card(APP_URL, title="ðŸ“± MÃ£ QR chia sáº» cho sinh viÃªn", key_suffix="admin")
    st.stop()


# ===== PHáº¦N 7: LUá»’NG SINH VIÃŠN (GIAO DIá»†N 2 Cá»˜T XANH NAVY GIá»NG MáºªU) =====
done = st.session_state.done
completed_count = len(done)
pct = (completed_count / len(surveys)) * 100 if surveys else 0.0
display_student = "áº¨n danh" if st.session_state.student_anon else st.session_state.student_alias
total_groups = len(surveys) + 1  # Bao gá»“m N1. ThÃ´ng tin chung vá» khÃ³a há»c
total_questions = sum(len(s["qs"]) for s in surveys)

col_hero, col_list = st.columns([1.25, 1])

with col_hero:
    st.markdown(
        f"""
        <div class="navy-hero">
            <div class="eyebrow">{esc(SUB_TAG)}</div>
            <h1>{esc(APP_NAME)}</h1>
            <p class="lead">Láº¯ng nghe ngÆ°á»i há»c â€“ NÃ¢ng cao cháº¥t lÆ°á»£ng giáº£ng dáº¡y â€“ PhÃ¡t triá»ƒn giÃ¡o dá»¥c bá»n vá»¯ng.</p>
            <p class="sub">Ã kiáº¿n cá»§a báº¡n giÃºp giáº£ng viÃªn Ä‘iá»u chá»‰nh cÃ¡ch dáº¡y vÃ  giÃºp nhÃ  trÆ°á»ng cáº£i tiáº¿n chÆ°Æ¡ng trÃ¬nh, Ä‘iá»u kiá»‡n há»c táº­p qua tá»«ng há»c ká»³. (Cháº¿ Ä‘á»™: <b>{esc(display_student)}</b> Â· <b>{esc(st.session_state.student_dept)}</b>)</p>
            <div class="hero-stats">
                <div>
                    <div class="hero-stat-num">{total_groups}</div>
                    <div class="hero-stat-lbl">nhÃ³m ná»™i dung</div>
                </div>
                <div>
                    <div class="hero-stat-num">{total_questions}</div>
                    <div class="hero-stat-lbl">tiÃªu chÃ­ Ä‘Ã¡nh giÃ¡</div>
                </div>
                <div>
                    <div class="hero-stat-num">5</div>
                    <div class="hero-stat-lbl">má»©c thang Likert</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("ðŸ“˜ Báº¯t Ä‘áº§u kháº£o sÃ¡t", use_container_width=False):
        st.session_state.show_survey_cards = True
        if not st.session_state.cur and surveys:
            st.session_state.cur = surveys[0]["id"]
        st.rerun()

with col_list:
    st.markdown('<div class="navy-panel-hdr">Bá»™ tiÃªu chÃ­ kháº£o sÃ¡t</div>', unsafe_allow_html=True)
    list_rows = [
        f'<div class="criteria-row"><span>1. ThÃ´ng tin chung vá» khÃ³a há»c ({esc(st.session_state.student_dept)})</span><span style="color:#0284C7;font-weight:700;">âœ“</span></div>'
    ]
    for s in surveys:
        status_mark = (
            f'<span style="color:#0D9488;font-weight:700;">{done[s["id"]]}/5</span>'
            if s["id"] in done
            else '<span style="color:#94A3B8;">ChÆ°a lÃ m</span>'
        )
        list_rows.append(f'<div class="criteria-row"><span>{esc(s["title"])}</span>{status_mark}</div>')
    st.markdown(f'<div class="criteria-list-card">{"".join(list_rows)}</div>', unsafe_allow_html=True)

st.markdown(
    f'<div class="prog-wrap"><div class="prog-fill" style="width:{pct:.0f}%"></div></div>'
    f'<div class="gcs-muted">Tiáº¿n Ä‘á»™ hoÃ n thÃ nh: {completed_count}/{len(surveys)} nhÃ³m tiÃªu chÃ­ Ä‘Ã¡nh giÃ¡</div>',
    unsafe_allow_html=True,
)

# Form lÃ m kháº£o sÃ¡t Ä‘ang má»Ÿ
if st.session_state.cur and st.session_state.cur in valid_ids:
    s_cur = next(x for x in surveys if x["id"] == st.session_state.cur)
    st.markdown(
        f'<div class="gcs-card"><h2>{esc(s_cur["icon"])} {esc(s_cur["title"])}</h2>'
        f'<div class="gcs-muted">1 = HoÃ n toÃ n khÃ´ng Ä‘á»“ng Ã½ Â· 5 = HoÃ n toÃ n Ä‘á»“ng Ã½ Â· Gá»­i á»Ÿ cháº¿ Ä‘á»™: <b>{esc(display_student)}</b></div></div>',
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
        ok = col_sub.form_submit_button("Gá»­i kháº£o sÃ¡t & Xem gá»£i Ã½ há»c táº­p")
        cancel = col_close.form_submit_button("ÄÃ³ng")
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
                "display_name": "áº¨n danh" if st.session_state.student_anon else display_student,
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
                st.toast("ÄÃ£ ghi nháº­n kháº£o sÃ¡t áº©n danh vÃ  Ä‘á»“ng bá»™ lÃªn Sheet.", icon="âœ…")
            else:
                st.toast("ÄÃ£ lÆ°u kháº£o sÃ¡t vÃ o há»‡ thá»‘ng (chÆ°a Ä‘á»“ng bá»™ Ä‘Æ°á»£c lÃªn Sheet).", icon="âš ï¸")
            st.rerun()
        elif cancel:
            st.session_state.cur = None
            st.rerun()

# Tháº» chá»n tá»«ng nhÃ³m tiÃªu chÃ­ kháº£o sÃ¡t
st.markdown("### Chá»n nhÃ³m tiÃªu chÃ­ Ä‘á»ƒ thá»±c hiá»‡n kháº£o sÃ¡t")
cols = st.columns(4)
for idx, s in enumerate(surveys):
    with cols[idx % 4]:
        score_txt = (
            f"<div class='gcs-muted'>Äiá»ƒm cá»§a báº¡n: <b>{done[s['id']]}/5</b></div>"
            if s["id"] in done
            else "<div class='gcs-muted'>ChÆ°a thá»±c hiá»‡n</div>"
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
        btn_label = "LÃ m láº¡i" if s["id"] in done else "Kháº£o sÃ¡t"
        if st.button(btn_label, key=f"open_{s['id']}", use_container_width=True):
            st.session_state.cur = s["id"]
            st.rerun()

# Káº¿t quáº£ & Gá»£i Ã½ há»c táº­p
st.markdown("### Káº¿t quáº£ kháº£o sÃ¡t & Gá»£i Ã½ há»c táº­p cá»§a báº¡n")
if not done:
    st.markdown(
        '<div class="gcs-card"><p>HÃ£y hoÃ n thÃ nh Ã­t nháº¥t 1 nhÃ³m tiÃªu chÃ­ phÃ­a trÃªn Ä‘á»ƒ xem Ä‘iá»ƒm Ä‘Ã¡nh giÃ¡ vÃ  nháº­n gá»£i Ã½ cáº£i thiá»‡n há»c táº­p phÃ¹ há»£p.</p></div>',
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
                f'<b>{v}/5 Â· {esc(lbl)}</b></div>'
            )
    tips_li = "".join(f"<li>{esc(t)}</li>" for t in lowest_survey["tips"])
    c_left, c_right = st.columns([1, 1.55])
    with c_left:
        st.markdown(f'<div class="gcs-card">{build_radar_svg(done, surveys)}</div>', unsafe_allow_html=True)
    with c_right:
        st.markdown(
            f'<div class="gcs-card">{"".join(bars_html)}'
            f'<div class="tips-box"><b>Gá»£i Ã½ há»c táº­p trá»ng tÃ¢m ({esc(lowest_survey["title"])} â€” {done[lowest_id]}/5):</b>'
            f"<ul>{tips_li}</ul></div></div>",
            unsafe_allow_html=True,
        )
    st.download_button(
        label="ðŸ“¥ Táº£i lá»™ trÃ¬nh gá»£i Ã½ há»c táº­p (.md)",
        data=build_markdown_report(done, surveys),
        file_name="goi_y_hoc_tap.md",
        mime="text/markdown",
    )

render_qr_card(APP_URL, title="ðŸ“± MÃ£ QR chia sáº» link kháº£o sÃ¡t", key_suffix="student")
