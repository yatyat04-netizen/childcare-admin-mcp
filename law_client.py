"""National Law Information Center client. Never embeds OC in output."""
import os, re
from datetime import date
from urllib.parse import quote
import httpx

BASE = "https://www.law.go.kr/DRF/"
CORE = {
    "보육": ["영유아보육법", "아동복지법", "아동학대범죄의 처벌 등에 관한 특례법"],
    "회계": ["사회복지사업법", "사회복지법인 및 사회복지시설 재무ㆍ회계 규칙", "보조금 관리에 관한 법률", "지방자치단체 보조금 관리에 관한 법률"],
    "노무": ["근로기준법", "최저임금법", "근로자퇴직급여 보장법", "고용보험법", "남녀고용평등과 일ㆍ가정 양립 지원에 관한 법률", "기간제 및 단시간근로자 보호 등에 관한 법률", "산업안전보건법"],
    "안전": ["어린이놀이시설 안전관리법", "식품위생법", "어린이 식생활안전관리 특별법", "감염병의 예방 및 관리에 관한 법률", "실내공기질 관리법", "소방시설 설치 및 관리에 관한 법률", "도로교통법"],
    "개인정보": ["개인정보 보호법", "아동ㆍ청소년의 성보호에 관한 법률"],
    "시설": ["건축법", "장애인ㆍ노인ㆍ임산부 등의 편의증진 보장에 관한 법률", "주택법", "공동주택관리법"],
}
def request(endpoint, **params):
    oc = os.getenv("LAW_GO_KR_OC")
    if not oc:
        raise RuntimeError("법령 API 인증 미설정")
    try:
        r = httpx.get(BASE + endpoint, params={"OC": oc, "type": "JSON", **params}, timeout=5)
        r.raise_for_status()
        data = r.json()
        if not isinstance(data, dict):
            raise ValueError()
        return data
    except (httpx.HTTPError, ValueError):
        raise RuntimeError("법령 API 응답 확인 실패") from None

def search(query, target="eflaw", page=1, body=False):
    if target not in {"eflaw","admrul","ordin"}:
        raise ValueError("지원하지 않는 자료 유형")
    data = request("lawSearch.do", target=target, query=query, display=30, page=page, search=2 if body else 1)
    root = next((v for v in data.values() if isinstance(v,dict)), {})
    records = root.get("law", root.get("admrul", root.get("ordin", [])))
    if isinstance(records, dict): records = [records]
    if not isinstance(records,list): records = []
    result = []
    for x in records:
        if not isinstance(x,dict): continue
        name = x.get("법령명한글") or x.get("행정규칙명") or x.get("자치법규명")
        mst = x.get("법령일련번호") or x.get("행정규칙일련번호") or x.get("자치법규일련번호")
        if not name or not mst: continue
        result.append({"name":name,"id":str(mst),"effective_date":x.get("시행일자"),"type":target,
                       "url":"https://www.law.go.kr/법령/"+quote(name) if target=="eflaw" else "https://www.law.go.kr/"})
    return {"results":result,"page":page,"total":root.get("totalCnt"),"checked_on":date.today().isoformat()}

def articles(mst, article=None):
    if not re.fullmatch(r"\d{1,12}", str(mst)): raise ValueError("잘못된 법령 일련번호")
    data=request("lawService.do",target="eflaw",MST=mst)
    law=data.get("법령")
    if not isinstance(law,dict): raise RuntimeError("법령 본문 확인 실패")
    meta=law.get("기본정보",{})
    units=law.get("조문",{}).get("조문단위",[])
    if isinstance(units,dict): units=[units]
    def content(obj):
        if isinstance(obj,dict):
            return "\n".join(str(v) if k in {"조문내용","항내용","호내용","목내용"} and isinstance(v,str) else content(v) for k,v in obj.items())
        if isinstance(obj,list): return "\n".join(content(v) for v in obj)
        return ""
    result=[]
    for u in units:
        if not isinstance(u,dict): continue
        num=str(u.get("조문번호",""))
        sub=str(u.get("조문가지번호","") or "")
        key=num+("의"+sub if sub and sub!="0" else "")
        if article and key!=str(article): continue
        result.append({"article":key,"title":u.get("조문제목"),"text":re.sub(r"\n{2,}","\n",content(u)).strip()})
    name=meta.get("법령명_한글") or meta.get("법령명한글") or meta.get("법령명")
    return {"name":name,"effective_date":meta.get("시행일자"),"checked_on":date.today().isoformat(),
            "url":"https://www.law.go.kr/법령/"+quote(name) if name else "https://www.law.go.kr/","articles":result}
