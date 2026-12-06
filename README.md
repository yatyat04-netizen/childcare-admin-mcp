# 보육나침반 2.0 (Childcare Compass)

어린이집 원장·보육교사를 위한 근거 조회 및 행정 지원 MCP 서버. 공식 기관의 서비스나 법률·회계 자문을 대체하지 않습니다.

## 실행

Python 3.11 이상. `pip install -r requirements.txt` 후 환경변수 LAW_GO_KR_OC에 본인의 국가법령정보 공동활용 인증값을 설정합니다. 인증값은 커밋하지 않습니다.

```sh
docker build -t childcare-compass .
docker run --rm --env-file .env -p 127.0.0.1:8000:8000 childcare-compass
```

.env.example을 .env로 복사하여 인증값을 로컬에서 설정합니다.
MCP 접속 경로는 /mcp이며 운영 시 HTTPS 역방향 프록시를 사용합니다.

## 기능
기존 법령·회계·놀이·평가·노무·공식문서 작성/검토·행정절차 8개 도구 유지.
추가: discover_childcare_laws (핵심 법령군 및 시행일 기준 법령 검색, 행정규칙·자치법규 후보 검색), get_current_law_articles (법령 일련번호로 조문 원문 조회).
검색 결과와 조문을 구분하며, 기존 지침 인덱스의 쪽수는 검증되지 않았으므로 생성하지 않습니다.

## 테스트
`python -m unittest discover -s tests -v`

## 공개 서비스 준비
- 법령 API 승인 범위 및 실제 응답 검증, 시행일/개정 이력 및 별표 검증.
- 지침 원본 권리 확인 및 PDF 페이지 기반 인덱스 재생성.
- 기관 유형·지역·재원별 검증 사례 작성, 회계 증빙 및 보존기간 표 원문 대조.
- HTTPS, 요청 제한, 개인정보 비식별화, 장애 모니터링, 정책 문서 및 운영자 정보 마련.
- ChatGPT: HTTPS MCP 서버 연결 후 플러그인 패키지 제출 및 심사.
- 카카오: 별도 스킬 API 및 AI 응답 생성 계층 필요. 콜백 및 이용량 제한 적용.
- 웹: 별도 사용자 인터페이스 및 서버 측 AI 호출 필요. 비밀키를 브라우저에 제공하지 않음.
공개 배포 전 위 사항을 완료하고 실제 운영 환경에서 테스트해야 합니다.

공식 자료: https://open.law.go.kr/ , https://developers.openai.com/plugins/deploy/submission
