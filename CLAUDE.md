# taebaeksan-clinic

'태백산 한의원' 홈페이지 시안. 단일 `index.html`(외부 의존: Google Fonts만).

- 출발점: `../baekrokdam-design/design.md`(참고 사이트 분석), `../baekrokdam-design/ux-review.md`(개선안)
- 방향: 참고 사이트 구조·개선안 반영 + 동양 수묵화 톤. 사진 대신 SVG 수묵 일러스트. 원장 자리만 사용자가 준 그림 `images/doctor.webp`(Gemini 생성)
- 주소·전화·원장 이름 등 실제 정보는 아직 없음 → `[교체]` 표시된 자리표시자
- 의료법 56조(치료경험담 광고 금지) 고려해 홈에 치료 후기는 넣지 않음
- 답변·문서는 한글
- 히어로 배경: `tools/gen_mountains.py`로 만든 겹겹 산+구름 SVG를 index.html에 인라인. 모양을 바꾸려면 스크립트의 `layers`·seed를 고쳐 다시 생성해 `.hero-art` 안 SVG를 교체
- 사용자가 준 참고 이미지(스톡 워터마크 있음)는 직접 쓰지 않고 분위기만 재현
- 한 파일 버전: `python3 -I tools/build_single.py` → taebaeksan-clinic.html (페이지 글자만 담은 글꼴 + 그림 base64 내장, 네트워크 필요)
