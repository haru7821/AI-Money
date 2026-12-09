"""2027 스마트 가계부 엑셀 템플릿 생성 스크립트."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, DataBarRule
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.utils import get_column_letter
import datetime as dt, sys

YEAR = 2027
ROWS = 2000
FONT = "맑은 고딕"
NAVY, MINT, LIGHT, GRAY = "1F3A5F", "3BB39A", "EEF5F3", "F4F5F7"
thin = Side(style="thin", color="D5DAE1")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
H = Font(name=FONT, bold=True, color="FFFFFF", size=11)
HF = PatternFill("solid", fgColor=NAVY)
B = Font(name=FONT, size=10)
WON = '#,##0"원";[Red]-#,##0"원";"-"'

INCOME = ["급여", "상여", "부수입", "이자/배당", "용돈/기타수입"]
EXPENSE = ["식비", "외식/배달", "카페/간식", "주거/관리비", "통신", "교통", "자동차",
           "생활용품", "의류/미용", "의료/건강", "교육", "문화/여가", "여행",
           "경조사/선물", "보험", "구독서비스", "반려동물", "육아", "저축/투자", "기타지출"]
PAY = ["신용카드", "체크카드", "현금", "계좌이체", "현금영수증", "간편결제"]
MONTHS = [f"{m}월" for m in range(1, 13)]

def header(ws, row, values, col=1):
    for i, v in enumerate(values):
        c = ws.cell(row=row, column=col + i, value=v)
        c.font, c.fill, c.border = H, HF, BORDER
        c.alignment = Alignment(horizontal="center", vertical="center")

def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = Font(name=FONT, bold=True, size=18, color=NAVY)
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(name=FONT, size=10, color="6B7280")
    ws.sheet_view.showGridLines = False

wb = Workbook()

# ---------- 사용법 ----------
g = wb.active; g.title = "사용법"
title(g, f"{YEAR} 스마트 가계부", "입력은 '거래내역' 시트 한 곳에서만. 나머지는 전부 자동 계산됩니다.")
steps = [
    ("1", "설정", "시작 잔액·월 예산·연 총급여를 입력하세요. 카테고리 이름은 자유롭게 바꿔도 됩니다."),
    ("2", "거래내역", "날짜 / 구분(수입·지출) / 카테고리 / 내용 / 금액 / 결제수단을 입력합니다. 드롭다운 제공."),
    ("3", "월별요약", "카테고리별 월간 합계와 예산 대비 사용률이 자동 계산됩니다. 예산 초과 시 빨간색."),
    ("4", "대시보드", "연간 수입·지출·저축률과 월별 차트, 지출 구성 차트를 확인합니다."),
    ("5", "연말정산", "결제수단별 사용액으로 신용카드 등 소득공제 예상치를 참고용으로 계산합니다."),
    ("TIP", "팁", "금액은 숫자만 입력(쉼표 X). 환불은 지출에 음수로 입력하면 됩니다."),
]
header(g, 4, ["단계", "시트", "설명"])
for r, row in enumerate(steps, start=5):
    for c, v in enumerate(row, start=1):
        cell = g.cell(row=r, column=c, value=v)
        cell.font, cell.border = B, BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    g.row_dimensions[r].height = 32
g.column_dimensions["A"].width = 8; g.column_dimensions["B"].width = 14; g.column_dimensions["C"].width = 80
g["A12"] = "Google 스프레드시트에서도 그대로 열립니다 (파일 > 가져오기)."
g["A12"].font = Font(name=FONT, size=10, italic=True, color="6B7280")

# ---------- 설정 ----------
s = wb.create_sheet("설정")
title(s, "설정", "노란 칸만 수정하세요.")
YEL = PatternFill("solid", fgColor="FFF7D6")
s["A4"], s["B4"] = "시작 잔액", 0
s["A5"], s["B5"] = "연 총급여 (연말정산용)", 40000000
for r in (4, 5):
    s.cell(row=r, column=1).font = Font(name=FONT, bold=True, size=10)
    c = s.cell(row=r, column=2); c.fill, c.number_format, c.border = YEL, WON, BORDER
header(s, 7, ["수입 카테고리"], col=1)
for i, v in enumerate(INCOME):
    c = s.cell(row=8 + i, column=1, value=v); c.fill, c.border, c.font = YEL, BORDER, B
header(s, 7, ["지출 카테고리", "월 예산"], col=3)
for i, v in enumerate(EXPENSE):
    c = s.cell(row=8 + i, column=3, value=v); c.fill, c.border, c.font = YEL, BORDER, B
    c = s.cell(row=8 + i, column=4, value=0); c.fill, c.border, c.number_format = YEL, BORDER, WON
header(s, 7, ["결제수단"], col=6)
for i, v in enumerate(PAY):
    c = s.cell(row=8 + i, column=6, value=v); c.fill, c.border, c.font = YEL, BORDER, B
header(s, 7, ["구분"], col=8)
s["H8"], s["H9"] = "수입", "지출"
for col, w in zip("ABCDEFGH", (24, 16, 16, 16, 3, 14, 3, 8)):
    s.column_dimensions[col].width = w
INC_RNG = f"설정!$A$8:$A${7+len(INCOME)}"
EXP_RNG = f"설정!$C$8:$C${7+len(EXPENSE)}"
PAY_RNG = f"설정!$F$8:$F${7+len(PAY)}"

# ---------- 거래내역 ----------
t = wb.create_sheet("거래내역")
title(t, "거래내역", "여기에만 입력하세요. 월 칸은 자동.")
cols = ["날짜", "구분", "카테고리", "내용", "금액", "결제수단", "월", "메모"]
header(t, 4, cols)
for col, w in zip("ABCDEFGH", (12, 8, 14, 28, 14, 12, 6, 24)):
    t.column_dimensions[col].width = w
t.freeze_panes = "A5"
last = 4 + ROWS
samples = [
    (dt.date(YEAR, 1, 2), "수입", "급여", "1월 급여", 3200000, "계좌이체"),
    (dt.date(YEAR, 1, 3), "지출", "식비", "마트 장보기", 87400, "체크카드"),
    (dt.date(YEAR, 1, 5), "지출", "구독서비스", "OTT", 13900, "신용카드"),
    (dt.date(YEAR, 1, 7), "지출", "저축/투자", "적금", 500000, "계좌이체"),
]
for r in range(5, last + 1):
    t.cell(row=r, column=1).number_format = "yyyy-mm-dd"
    t.cell(row=r, column=5).number_format = WON
    t.cell(row=r, column=7, value=f'=IF(A{r}="","",MONTH(A{r}))')
    t.cell(row=r, column=7).font = Font(name=FONT, size=10, color="9CA3AF")
for i, row in enumerate(samples):
    for c, v in enumerate(row, start=1):
        t.cell(row=5 + i, column=c, value=v).font = B
dv_type = DataValidation(type="list", formula1="=설정!$H$8:$H$9", allow_blank=True)
dv_cat = DataValidation(type="list", allow_blank=True,
    formula1=f'=IF($B5="수입",{INC_RNG},{EXP_RNG})')
dv_cat.showErrorMessage = False
dv_pay = DataValidation(type="list", formula1=f"={PAY_RNG}", allow_blank=True)
dv_date = DataValidation(type="date", operator="between",
    formula1=f"DATE({YEAR},1,1)", formula2=f"DATE({YEAR},12,31)", allow_blank=True)
dv_date.error = f"{YEAR}년 날짜를 입력하세요"; dv_date.showErrorMessage = True
for dv, col in ((dv_type, "B"), (dv_cat, "C"), (dv_pay, "F"), (dv_date, "A")):
    t.add_data_validation(dv); dv.add(f"{col}5:{col}{last}")
t.auto_filter.ref = f"A4:H{last}"

D = f"거래내역!$A$5:$A${last}"; TY = f"거래내역!$B$5:$B${last}"
CA = f"거래내역!$C$5:$C${last}"; AM = f"거래내역!$E$5:$E${last}"
PY = f"거래내역!$F$5:$F${last}"; MO = f"거래내역!$G$5:$G${last}"

# ---------- 월별요약 ----------
m = wb.create_sheet("월별요약")
title(m, "월별 요약", "자동 계산 — 수정하지 마세요.")
header(m, 4, ["카테고리", "월 예산"] + MONTHS + ["연간 합계", "월 평균", "연 예산 대비"])
r = 5
m.cell(row=r, column=1, value="▶ 수입").font = Font(name=FONT, bold=True, color=MINT); r += 1
inc_start = r
for i, cat in enumerate(INCOME):
    m.cell(row=r, column=1, value=f"=설정!A{8+i}")
    for k in range(12):
        m.cell(row=r, column=3 + k, value=f'=SUMIFS({AM},{TY},"수입",{CA},$A{r},{MO},{k+1})')
    r += 1
inc_end = r - 1
m.cell(row=r, column=1, value="수입 합계").font = Font(name=FONT, bold=True)
for k in range(12):
    col = get_column_letter(3 + k)
    m.cell(row=r, column=3 + k, value=f'=SUMIFS({AM},{TY},"수입",{MO},{k+1})')
INC_TOT = r; r += 2
m.cell(row=r, column=1, value="▶ 지출").font = Font(name=FONT, bold=True, color="D9534F"); r += 1
exp_start = r
for i, cat in enumerate(EXPENSE):
    m.cell(row=r, column=1, value=f"=설정!C{8+i}")
    m.cell(row=r, column=2, value=f"=설정!D{8+i}")
    for k in range(12):
        m.cell(row=r, column=3 + k, value=f'=SUMIFS({AM},{TY},"지출",{CA},$A{r},{MO},{k+1})')
    m.cell(row=r, column=17, value=f'=IF($B{r}=0,"",O{r}/($B{r}*12))')
    m.cell(row=r, column=17).number_format = "0%"
    r += 1
exp_end = r - 1
m.cell(row=r, column=1, value="지출 합계").font = Font(name=FONT, bold=True)
m.cell(row=r, column=2, value=f"=SUM(B{exp_start}:B{exp_end})")
for k in range(12):
    m.cell(row=r, column=3 + k, value=f'=SUMIFS({AM},{TY},"지출",{MO},{k+1})')
EXP_TOT = r; r += 2
m.cell(row=r, column=1, value="순저축 (수입-지출)").font = Font(name=FONT, bold=True)
for k in range(13):
    col = get_column_letter(3 + k)
    m.cell(row=r, column=3 + k, value=f"={col}{INC_TOT}-{col}{EXP_TOT}")
NET = r; r += 1
m.cell(row=r, column=1, value="누적 잔액").font = Font(name=FONT, bold=True)
for k in range(12):
    col = get_column_letter(3 + k)
    prev = "설정!$B$4" if k == 0 else f"{get_column_letter(2 + k)}{r}"
    m.cell(row=r, column=3 + k, value=f"={prev}+{col}{NET}")
BAL = r
for row in range(5, r + 1):
    if m.cell(row=row, column=1).value and row not in (5, exp_start - 1):
        m.cell(row=row, column=15, value=f"=SUM(C{row}:N{row})")
        m.cell(row=row, column=16, value=f"=O{row}/12")
    for c in range(1, 18):
        cell = m.cell(row=row, column=c)
        cell.border = BORDER
        if c >= 2 and c <= 16: cell.number_format = WON
        if cell.font.bold is not True: cell.font = B
for row in (INC_TOT, EXP_TOT, NET, BAL):
    for c in range(1, 17):
        m.cell(row=row, column=c).fill = PatternFill("solid", fgColor=LIGHT)
        m.cell(row=row, column=c).font = Font(name=FONT, bold=True, size=10)
m.cell(row=BAL, column=15, value=None); m.cell(row=BAL, column=16, value=None)
# 예산 초과 = 빨강
red = PatternFill("solid", fgColor="FDE2E1")
m.conditional_formatting.add(f"C{exp_start}:N{exp_end}",
    CellIsRule(operator="greaterThan", formula=[f"AND($B{exp_start}>0,$B{exp_start}"], fill=red))
from openpyxl.formatting.rule import FormulaRule
m.conditional_formatting._cf_rules.clear()
m.conditional_formatting.add(f"C{exp_start}:N{exp_end}",
    FormulaRule(formula=[f"AND($B{exp_start}>0,C{exp_start}>$B{exp_start})"], fill=red,
                font=Font(color="B42318", bold=True)))
m.conditional_formatting.add(f"Q{exp_start}:Q{exp_end}",
    DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1.5, color=MINT))
m.column_dimensions["A"].width = 18; m.column_dimensions["B"].width = 12
for c in range(3, 18): m.column_dimensions[get_column_letter(c)].width = 11.5
m.freeze_panes = "C5"

# ---------- 대시보드 ----------
d = wb.create_sheet("대시보드", 1)
title(d, f"{YEAR} 대시보드", "한눈에 보는 올해 돈의 흐름")
cards = [("연간 수입", f"=월별요약!O{INC_TOT}", WON), ("연간 지출", f"=월별요약!O{EXP_TOT}", WON),
         ("순저축", f"=월별요약!O{NET}", WON),
         ("저축률", f"=IF(월별요약!O{INC_TOT}=0,0,월별요약!O{NET}/월별요약!O{INC_TOT})", "0.0%"),
         ("현재 잔액", f'=설정!B4+월별요약!O{NET}', WON)]
for i, (lab, f, fmt) in enumerate(cards):
    col = 1 + i * 2
    a = d.cell(row=4, column=col, value=lab)
    a.font = Font(name=FONT, size=10, color="FFFFFF", bold=True); a.fill = HF
    v = d.cell(row=5, column=col, value=f)
    v.font = Font(name=FONT, size=16, bold=True, color=NAVY); v.number_format = fmt
    v.fill = PatternFill("solid", fgColor=LIGHT)
    d.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col + 1)
    d.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
    a.alignment = v.alignment = Alignment(horizontal="center", vertical="center")
d.row_dimensions[5].height = 36
for c in range(1, 12): d.column_dimensions[get_column_letter(c)].width = 11
# 차트용 표
header(d, 30, ["월", "수입", "지출", "순저축"])
for k in range(12):
    col = get_column_letter(3 + k)
    d.cell(row=31 + k, column=1, value=MONTHS[k])
    d.cell(row=31 + k, column=2, value=f"=월별요약!{col}{INC_TOT}")
    d.cell(row=31 + k, column=3, value=f"=월별요약!{col}{EXP_TOT}")
    d.cell(row=31 + k, column=4, value=f"=월별요약!{col}{NET}")
    for c in range(2, 5): d.cell(row=31 + k, column=c).number_format = WON
header(d, 30, ["지출 카테고리", "연간"], col=7)
for i in range(len(EXPENSE)):
    rr = exp_start + i
    d.cell(row=31 + i, column=7, value=f"=월별요약!A{rr}")
    d.cell(row=31 + i, column=8, value=f"=월별요약!O{rr}").number_format = WON
bar = BarChart(); bar.title = "월별 수입 vs 지출"; bar.height, bar.width = 7.5, 17
bar.add_data(Reference(d, min_col=2, max_col=3, min_row=30, max_row=42), titles_from_data=True)
bar.set_categories(Reference(d, min_col=1, min_row=31, max_row=42))
d.add_chart(bar, "A7")
pie = PieChart(); pie.title = "지출 구성"; pie.height, pie.width = 7.5, 10
pie.add_data(Reference(d, min_col=8, min_row=30, max_row=30 + len(EXPENSE)), titles_from_data=True)
pie.set_categories(Reference(d, min_col=7, min_row=31, max_row=30 + len(EXPENSE)))
d.add_chart(pie, "I7")
d["A29"] = "차트 데이터 (자동)"; d["A29"].font = Font(name=FONT, size=9, color="9CA3AF")

# ---------- 연말정산 ----------
y = wb.create_sheet("연말정산")
title(y, "신용카드 등 소득공제 예상 (참고용)",
      "실제 공제액은 국세청 간소화 자료·공제 한도·전통시장/대중교통 등 추가 항목에 따라 달라집니다.")
header(y, 4, ["결제수단", "연간 사용액", "공제율"])
rates = {"신용카드": 0.15, "체크카드": 0.30, "현금영수증": 0.30}
for i, p in enumerate(rates):
    y.cell(row=5 + i, column=1, value=p)
    y.cell(row=5 + i, column=2, value=f'=SUMIFS({AM},{TY},"지출",{PY},A{5+i})').number_format = WON
    y.cell(row=5 + i, column=3, value=rates[p]).number_format = "0%"
rows = [
    ("총급여", "=설정!B5"),
    ("최저 사용금액 (총급여 25%)", "=B10*0.25"),
    ("카드 등 총 사용액", "=SUM(B5:B7)"),
    ("공제 대상 초과사용액", "=MAX(0,B12-B11)"),
    ("예상 공제액 (기본 한도 전)",
     "=IF(B13=0,0,IF(B5>=B11,B13*0.15,MAX(0,B6+B7-(B11-B5))*0.30))"),
    ("기본 공제 한도", "=IF(B10<=70000000,3000000,2500000)"),
    ("예상 소득공제액", "=MIN(B14,B15)"),
]
for i, (lab, f) in enumerate(rows):
    y.cell(row=10 + i, column=1, value=lab).font = Font(name=FONT, bold=(i == 6), size=10)
    c = y.cell(row=10 + i, column=2, value=f); c.number_format = WON
    if i == 6: c.font = Font(name=FONT, bold=True, size=12, color=NAVY)
    for col in (1, 2): y.cell(row=10 + i, column=col).border = BORDER
tip = y.cell(row=18, column=1, value=(
    "TIP: 총급여의 25%까지는 혜택이 같은 신용카드(포인트·할인)를, 25% 초과분부터는 공제율이 높은 "
    "체크카드·현금영수증을 쓰는 것이 일반적으로 유리합니다."))
tip.font = Font(name=FONT, size=10, color="374151"); tip.alignment = Alignment(wrap_text=True)
y.merge_cells("A18:C20")
y.column_dimensions["A"].width = 30; y.column_dimensions["B"].width = 18; y.column_dimensions["C"].width = 30

for ws in wb.worksheets:
    ws.sheet_properties.tabColor = MINT if ws.title in ("거래내역", "설정") else NAVY
wb.active = 0
out = sys.argv[1] if len(sys.argv) > 1 else f"product/{YEAR}_스마트가계부.xlsx"
wb.save(out); print("saved", out)
