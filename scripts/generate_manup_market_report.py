from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "ManUp_MVP_시장성_재검토_보고서.pdf"


def register_fonts() -> tuple[str, str]:
    regular = Path(r"C:\Windows\Fonts\malgun.ttf")
    bold = Path(r"C:\Windows\Fonts\malgunbd.ttf")
    pdfmetrics.registerFont(TTFont("Malgun", str(regular)))
    pdfmetrics.registerFont(TTFont("Malgun-Bold", str(bold)))
    return "Malgun", "Malgun-Bold"


FONT, BOLD = register_fonts()


def make_styles():
    styles = getSampleStyleSheet()
    base = ParagraphStyle(
        "KoreanBase",
        parent=styles["Normal"],
        fontName=FONT,
        fontSize=9.6,
        leading=15,
        textColor=colors.HexColor("#1f2933"),
        wordWrap="CJK",
        alignment=TA_LEFT,
        spaceAfter=5,
    )
    return {
        "base": base,
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base,
            fontName=BOLD,
            fontSize=24,
            leading=32,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#111827"),
            spaceAfter=12,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base,
            fontSize=11,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#51606f"),
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base,
            fontName=BOLD,
            fontSize=16,
            leading=23,
            textColor=colors.HexColor("#111827"),
            spaceBefore=6,
            spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base,
            fontName=BOLD,
            fontSize=12.5,
            leading=18,
            textColor=colors.HexColor("#1f2933"),
            spaceBefore=8,
            spaceAfter=5,
        ),
        "small": ParagraphStyle(
            "Small",
            parent=base,
            fontSize=8,
            leading=12,
            textColor=colors.HexColor("#697586"),
        ),
        "callout": ParagraphStyle(
            "Callout",
            parent=base,
            fontName=BOLD,
            fontSize=11,
            leading=17,
            textColor=colors.HexColor("#1f2933"),
            backColor=colors.HexColor("#f2f5f3"),
            borderPadding=8,
            spaceAfter=10,
        ),
        "table_header": ParagraphStyle(
            "TableHeader",
            parent=base,
            fontName=BOLD,
            fontSize=8.5,
            leading=12,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "table": ParagraphStyle(
            "Table",
            parent=base,
            fontSize=8.2,
            leading=12,
        ),
    }


S = make_styles()


def p(text: str, style: str = "base") -> Paragraph:
    return Paragraph(text, S[style])


def bullet(text: str) -> Paragraph:
    return p(f"• {text}")


def table(data, col_widths, header=True):
    rows = []
    for ridx, row in enumerate(data):
        row_style = "table_header" if ridx == 0 and header else "table"
        rows.append([p(str(cell), row_style) for cell in row])
    t = Table(rows, colWidths=col_widths, repeatRows=1 if header else 0, hAlign="LEFT")
    style = [
        ("FONTNAME", (0, 0), (-1, -1), FONT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d6dce2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        style.extend(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#26362f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ]
        )
    for i in range(1 if header else 0, len(rows)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f7f8fa")))
    t.setStyle(TableStyle(style))
    return t


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8)
    canvas.setFillColor(colors.HexColor("#697586"))
    canvas.drawString(18 * mm, 12 * mm, "ManUp 시장성 및 MVP 재검토 보고서")
    canvas.drawRightString(192 * mm, 12 * mm, str(canvas.getPageNumber()))
    canvas.restoreState()


def cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#26362f"))
    canvas.rect(0, 0, 210 * mm, 297 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#d7b56d"))
    canvas.rect(0, 0, 210 * mm, 16 * mm, stroke=0, fill=1)
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="ManUp MVP 시장성 재검토 보고서",
        author="Codex",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin + 6 * mm, doc.width, doc.height - 6 * mm, id="normal")
    doc.addPageTemplates(
        [
            PageTemplate(id="cover", frames=frame, onPage=cover),
            PageTemplate(id="body", frames=frame, onPage=header_footer),
        ]
    )

    story = [NextPageTemplate("body"), Spacer(1, 58 * mm)]
    story += [
        p("ManUp 시장성 및 MVP 재검토 보고서", "cover_title"),
        p("남성갱년기 관리 플랫폼 기획서 v3 기반 보완 분석", "cover_sub"),
        p("작성일: 2026년 5월 14일", "cover_sub"),
        Spacer(1, 16 * mm),
        p(
            "핵심 결론: ManUp은 시장성은 있으나, 1차 진입 메시지는 '남성갱년기'보다 "
            "'4050 남성 컨디션·회복력 관리'가 더 안전하고 넓다. 제품 내부는 남성갱년기 특화 엔진으로 설계한다.",
            "cover_sub",
        ),
        PageBreak(),
    ]

    story += [
        p("1. Executive Summary", "h1"),
        p(
            "ManUp은 국내에서 아직 명확한 카테고리 리더가 없는 4050 남성 건강관리 영역을 겨냥한다. "
            "기획서의 강점은 30초 체크인, AI 루틴, 병원 상담 리포트, 한국형 식단, 익명 커뮤니티처럼 "
            "문제-행동-리포트를 연결하는 구조에 있다. 다만 현재 기획은 1차 MVP로는 범위가 넓고, "
            "'갱년기'를 정면에 내세울 경우 사용자의 심리 장벽과 의료 규제 리스크가 커질 수 있다.",
        ),
        p(
            "추천 포지셔닝은 겉으로는 '4050 남성 컨디션·회복력 관리 앱', 내부적으로는 "
            "'남성갱년기 특화 분석 엔진'이다. 이렇게 하면 초기 유입 장벽을 낮추면서도, 2~4주 데이터가 쌓인 뒤 "
            "갱년기 관련 인사이트와 병원 상담 리포트로 전문성을 강화할 수 있다.",
            "callout",
        ),
        p("2. 시장성 판단", "h1"),
        bullet("실제 문제: 45~55세 남성은 피로, 수면, 집중력, 성욕, 근력, 복부비만, 의욕 저하를 겪지만 이를 공개적으로 말하거나 병원에 바로 가기 어렵다."),
        bullet("경쟁 공백: 삼성헬스, 닥터나우, 카카오헬스케어는 강력하지만 남성갱년기 특화가 아니다. 기존 남성갱년기 정보 앱은 지속 사용 구조가 약하다."),
        bullet("글로벌 검증: Hims & Hers 같은 남성 헬스케어 기업은 '민감한 남성 건강 문제를 디지털로 해결'하는 수요를 검증했다."),
        bullet("한국형 기회: 카카오·네이버 로그인, 알림, 익명 커뮤니티, 가족 공유 카드, 병원 상담용 리포트는 한국 4050 사용자에게 적합한 진입 장치가 될 수 있다."),
        Spacer(1, 4 * mm),
        table(
            [
                ["판단 항목", "시장성 평가", "보완 필요"],
                ["수요", "피로·수면·집중력·회복력 저하라는 실질 문제가 존재", "갱년기 대신 컨디션 문제로 첫 진입"],
                ["경쟁", "남성갱년기 전문 앱 부재, 종합 헬스케어 앱은 범용적", "삼성헬스·유튜브·영양제 브랜드까지 경쟁자로 봐야 함"],
                ["수익화", "4주 분석 리포트와 병원 상담 PDF는 유료 명분이 있음", "월 구독 전환 전 1회권/체험권으로 지불 의사 검증"],
                ["규제", "건강관리 참고 도구로 시작하면 가능", "진단·치료·처방·테스토스테론 예측 표현 회피"],
            ],
            [32 * mm, 70 * mm, 72 * mm],
        ),
        Spacer(1, 6 * mm),
        p("3. 포지셔닝 옵션 비교", "h1"),
        table(
            [
                ["옵션", "장점", "단점", "추천 사용처"],
                ["남성갱년기 앱", "카테고리와 검색 키워드가 선명함. 병원 리포트와 증상 분석 가치가 바로 이해됨.", "인정 장벽이 높고 앱 설치·알림 노출이 부담될 수 있음. 의료 규제 표현 리스크가 커짐.", "문제 자각 유저, 병원·콘텐츠 제휴"],
                ["4050 컨디션·회복력 앱", "부담 없이 시작 가능. 수면·피로·집중력·회복력 등 더 넓은 시장을 흡수함.", "차별성이 흐려질 수 있음. 범용 웰니스 앱처럼 보이면 유료 전환이 약함.", "초기 앱 설치, 광고, 가족·배우자 유입"],
                ["혼합 전략", "겉은 낮은 장벽, 속은 전문 엔진. 2~4주 데이터 후 갱년기 관련 인사이트로 자연스럽게 전환.", "메시지 설계가 정교해야 함. 랜딩·앱·리포트 문구 일관성이 중요.", "ManUp 1차 출시 추천안"],
            ],
            [31 * mm, 51 * mm, 51 * mm, 41 * mm],
        ),
        PageBreak(),
        p("4. MVP 포함 기능", "h1"),
        p("초기 제품은 '기록하고 끝나는 앱'이 아니라, 30초 체크인에서 행동과 리포트까지 이어지는 하나의 루프를 완성해야 한다."),
        table(
            [
                ["기능", "MVP 포함 이유", "구현 범위"],
                ["30초 체크인", "진입 장벽을 낮추고 개인화 데이터의 출발점이 됨", "수면질, 에너지, 기분, 집중력, 뇌안개, 성욕, 근력감 7개 항목"],
                ["오늘의 루틴", "기록 후 즉시 행동으로 연결해야 유지율이 생김", "AI 표현은 '제안'으로 제한. 1~3개 짧은 루틴 제공"],
                ["4주 패턴 요약", "사용자가 돈을 낼 수 있는 첫 가치 지점", "히트맵, 추이, 루틴 실천일 오버레이, 짧은 인사이트"],
                ["병원 상담 리포트", "ManUp만의 강한 차별점이자 유료 전환 장치", "A4 1장 PDF. 진단 대신 상담 준비 자료로 명시"],
                ["기본 계정/온보딩", "민감 데이터 보호와 반복 사용에 필요", "카카오/네이버는 이후 연동 가능. MVP는 이메일 또는 간편 로그인부터"],
            ],
            [34 * mm, 66 * mm, 74 * mm],
        ),
        Spacer(1, 5 * mm),
        p("5. 후순위 기능", "h1"),
        table(
            [
                ["기능", "후순위 이유", "권장 시점"],
                ["한국형 식단 사진 분석", "매력적이지만 음식 인식·영양 DB·오분류 대응 비용이 큼", "체크인/리포트 유료 전환 검증 후"],
                ["관계 케어 카드", "차별적이나 공유 심리와 문구 설계가 민감함", "가족 유입 채널 검증 후"],
                ["직장 생존 모드", "좋은 차별점이지만 캘린더·알림 맥락 판단이 필요", "개인 패턴 데이터가 2~4주 이상 쌓인 뒤"],
                ["챌린지/커뮤니티", "초기 활성화가 어렵고 건강정보 오남용 관리가 필요", "운영자 큐레이션 Q&A부터 시작"],
                ["결제/구독 풀세트", "초기에는 결제 시스템보다 지불 의사 검증이 먼저", "리포트 1회권 또는 베타 Pro로 검증"],
            ],
            [38 * mm, 84 * mm, 52 * mm],
        ),
        Spacer(1, 5 * mm),
        p("6. 제외하거나 조심할 기능", "h1"),
        bullet("원격진료·처방 직접 연계: 초기 MVP에서는 제외. 병원 상담 준비 리포트까지만 제공한다."),
        bullet("테스토스테론 저하 예측/진단: '유사 패턴', '상담 권장', '건강관리 참고' 표현으로 제한한다."),
        bullet("완료 전 알람 해제 불가형 강제 알림: 앱 삭제를 부를 수 있다. 초기는 부드러운 넛지와 스트릭 중심으로 설계한다."),
        bullet("완전 자유 익명 커뮤니티: 영양제 광고, 치료 경험담 오남용, 잘못된 의료 정보 확산 위험이 있어 운영자 큐레이션부터 시작한다."),
        PageBreak(),
        p("7. 놓친 보완 포인트", "h1"),
        table(
            [
                ["보완 영역", "현재 기획의 빈틈", "권장 보완"],
                ["문제 인식 전 단계", "사용자가 스스로 갱년기라고 인정하기 전 유입 경로가 약함", "피로·회복력·집중력 체크로 시작하고 앱 내부에서 갱년기 가능성을 설명"],
                ["신뢰 설계", "AI 루틴 신뢰 근거와 한계 안내가 부족함", "전문의 감수, 출처, AI 한계, 위험 증상 안내, 개인정보 보호를 제품 화면에 포함"],
                ["배우자 유입", "4050 남성이 직접 찾지 않을 가능성 반영이 약함", "웹사이트에 배우자용 설명 페이지와 공유 가능한 상태 설명 콘텐츠 추가"],
                ["경쟁 정의", "헬스케어 앱만 경쟁자로 봄", "유튜브 건강 채널, 영양제 브랜드, 네이버 카페, 비뇨기과 광고까지 경쟁자로 포함"],
                ["유료화 검증", "월 12,900원 구독 가정이 빠름", "4주 리포트 1회권, 병원 리포트 단건, 베타 Pro로 가격 민감도 테스트"],
            ],
            [34 * mm, 70 * mm, 70 * mm],
        ),
        Spacer(1, 6 * mm),
        p("8. 1차 검증 실험 제안", "h1"),
        bullet("랜딩 A/B 테스트: A안은 '남성갱년기 관리', B안은 '4050 컨디션·회복력 체크'로 광고·검색 전환율 비교."),
        bullet("가짜 문 없는 리포트 수요 검증: 30초 체크인 후 '4주 분석 리포트 받기' 대기 신청 또는 결제 의향 버튼 측정."),
        bullet("10~20명 인터뷰: 45~55세 남성, 배우자, 비뇨의학과/내분비내과 관계자에게 메시지 부담감과 지불 의사 확인."),
        bullet("콘텐츠 SEO 테스트: '50대 남자 피로', '남성갱년기 자가진단', '집중력 저하 회복' 키워드별 유입 품질 비교."),
        Spacer(1, 6 * mm),
        p("9. 추천 1차 제품 정의", "h1"),
        p(
            "ManUp 1차 제품은 '45~55세 남성이 예전 같지 않은 피로, 수면, 집중력, 근력, 성욕 변화를 "
            "30초 체크인으로 기록하고, 4주 뒤 내 몸의 패턴과 병원 상담용 리포트를 받는 앱'으로 정의한다. "
            "이는 기획서의 큰 비전을 포기하는 것이 아니라, 시장 진입을 위한 가장 작은 신뢰 루프를 먼저 완성하는 접근이다.",
            "callout",
        ),
        p("10. 참고 자료", "h1"),
        p("• 원본: 260513_맨업_ManUp_기획서_v3.pdf, 2026년 5월"),
        p("• Hims & Hers FY2025 Results / SEC 8-K: https://www.sec.gov/Archives/edgar/data/1773751/000177375126000019/hims-20251231x8xkearningsr.htm"),
        p("• 식품의약품안전처 디지털치료기기 허가·심사 가이드라인: https://www.mfds.go.kr/"),
        p("• 보건복지부 비대면진료 시범사업 지침 개정안, 2025-10-27: https://www.mohw.go.kr/"),
    ]

    doc.build(story)


if __name__ == "__main__":
    build()
    print(OUT)
