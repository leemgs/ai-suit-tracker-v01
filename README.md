<p align="center">
  <img src="assets/repo-logo.svg" alt="ai-suit-tracker-v01 logo" width="100%">
</p>

# AI Lawsuit Tracker (GitHub Actions)

Google Custom Search JSON API를 사용하여 `keywords.txt`에 정의된 키워드(예: `AI 소송`, `AI lawsuit`)로
정기적으로 뉴스를 검색하고, 관련 AI 소송 정보를 GitHub Issues로 자동 업로드하는 워크플로우입니다.

## 상태

- GitHub Actions 워크플로 파일이 `.github/workflows/ai-lawsuit-tracker.yml.disabled`로 이름이 바뀌어 있어 **현재 자동 실행되지 않습니다.**
  다시 사용하려면 `.github/workflows/ai-lawsuit-tracker.yml`로 이름을 되돌리면 됩니다.
- `seen.json`에는 이전 실행에서 처리한 기사 URL(현재 423건)과 생성된 Issue 링크가 기록되어 있습니다.

## 기능 개요

- **검색 주기**: 워크플로 cron `0 */2 * * *` (UTC 기준 **2시간 간격**), `workflow_dispatch` 수동 실행 가능
- **검색 키워드**: `keywords.txt`에 한 줄당 하나씩 정의
- **데이터 수집**:
  - Google Custom Search JSON API로 뉴스/웹 검색 (`dateRestrict=d<DATE_RESTRICT_DAYS>`)
  - 기사 페이지를 BeautifulSoup으로 파싱하여 제목·메타 설명·본문 추출 (본문이 짧으면 `html2text` 사용)
- **추출 필드**:
  - 원고(Plaintiff) / 피고(Defendant) — `A v. B`, `원고: … 피고: …`, `…가 …상대로 소송` 패턴
  - 소송번호(Case No.) — `Case No.`, `Docket No.`, `No. 23-cv-1234`, `2025가합12345` 등의 패턴
  - 소송이유 — 고정값 **"AI 모델 학습을 위해 불법으로 데이터셋을 이용"**
  - 국가 — 기사 도메인의 TLD 기준(kr/jp/uk/au/nz/de/fr/it/ca, 그 외는 미국)
  - 법원 정보 — 본문의 법원 명칭(U.S. District Court, Court of Appeals, 지방법원/고등법원/대법원 등)
  - 관련기사 웹주소
  - 소송 번호 Tracker 웹주소 — `courtlistener.com`, `law.justia.com`, `casetext.com`, `casemine.com` 대상 2차 검색 결과
- **추가 분석**:
  - **요약(Summary)**: 메타 설명 또는 본문의 앞 3문장
  - **결론(Conclusion)**, **시사점(Implications)**: 키워드(저작권/fair use/개인정보) 기반 템플릿
- **Issue 생성**: 기사마다 `[AI 소송] <기사 제목>` Issue를 `ai-lawsuit`, `automation` 라벨로 생성
- **중복 방지**:
  - `seen.json`에 이미 처리한 기사 URL 기록
  - Issue 생성에 성공할 때마다 `seen.json`을 원자적으로 저장하여 로컬 재시도 시 중복을 줄임
  - 비활성 워크플로의 성공 시 커밋·푸시 단계와 별개이며, Issue 생성 후 저장 실패 또는 워크플로 실패 시 중복 가능성이 남아 있습니다.

## 폴더 구조

```text
.
├─ README.md
├─ keywords.txt                 # 검색 키워드 (한 줄에 하나)
├─ requirements.txt
├─ seen.json                    # 처리한 기사 URL 기록 (중복 방지)
├─ app/
│  └─ main.py                   # 트래커 본체
├─ tests/
│  └─ test_extract_case_number.py
└─ .github/
   └─ workflows/
      └─ ai-lawsuit-tracker.yml.disabled   # 비활성화된 워크플로
```

## 사전 준비

1. **Google Custom Search JSON API 키 발급**
   - Google Cloud Console에서 API를 활성화하고 API 키 발급
2. **Custom Search Engine(CSE) 생성**
   - https://cse.google.com/cse/ 에서 검색 엔진 생성
   - 전체 웹을 대상으로 할 수도 있고, 특정 뉴스/법률 사이트로 도메인 화이트리스트를 구성할 수도 있음
   - 생성된 **검색 엔진 ID**(cx)를 확보
3. 리포지토리 Settings → *Secrets and variables* → *Actions* 에서 아래 시크릿을 추가합니다.
   - `GOOGLE_API_KEY` : Google Custom Search JSON API 키
   - `GOOGLE_CSE_ID` : Custom Search Engine ID (cx)

## 요구 사항

- Python 3 (워크플로는 3.11 사용)
- `requirements.txt`: `requests`, `beautifulsoup4`, `lxml`, `tldextract`, `python-dateutil`, `html2text`

## 설정 (환경 변수)

| 이름 | 기본값 | 설명 |
|---|---|---|
| `GOOGLE_API_KEY` | (필수) | Google Custom Search JSON API 키. 없으면 시작 시 종료 |
| `GOOGLE_CSE_ID` | (필수) | Custom Search Engine ID (cx). 없으면 시작 시 종료 |
| `GITHUB_REPOSITORY` | - | Issue를 만들 리포지토리 (`owner/repo`) |
| `GITHUB_TOKEN` 또는 `GH_TOKEN` | - | Issue 생성용 토큰 |
| `DATE_RESTRICT_DAYS` | `3` | 최근 며칠 이내의 기사 위주로 검색할지 |
| `MAX_RESULTS_PER_KEYWORD` | `8` | 키워드당 최대 검색 결과 수 (API 제한으로 최대 10) |
| `KEYWORDS_FILE` | `keywords.txt` | 키워드 파일 경로 |
| `SEEN_FILE` | `seen.json` | 중복 방지 기록 파일 경로 |

워크플로에서는 `DATE_RESTRICT_DAYS=3`, `MAX_RESULTS_PER_KEYWORD=8`로 지정하고, `GITHUB_TOKEN`은 `secrets.GITHUB_TOKEN || github.token`을 사용합니다.

## `keywords.txt` 예시

```text
AI 소송
AI lawsuit
```

- 한 줄에 하나의 검색 키워드를 적습니다.
- 필요 시 다른 언어 키워드도 추가 가능합니다.

## 로컬에서 수동 실행

```bash
pip install -r requirements.txt

export GOOGLE_API_KEY="YOUR_API_KEY"
export GOOGLE_CSE_ID="YOUR_CSE_ID"
export GITHUB_REPOSITORY="yourname/yourrepo"
export GITHUB_TOKEN="YOUR_TOKEN"

python app/main.py
```

> 실제 Google API 호출과 GitHub Issue 생성이 일어나므로, 테스트 시 쿼리 수와 호출 간격에 주의하세요.
> 로컬에서 실제 Issue를 만들고 싶지 않다면 `create_issue` 함수를 콘솔 출력만 하도록 바꿔서 테스트할 수 있습니다.

## 테스트

```bash
python -m unittest discover -s tests -v
```

테스트는 네트워크 없이 소송번호 추출 및 중복 방지 기록의 원자적 저장·부분 실패 후 재시도 로직을 확인합니다.

## Issue 본문 예시 형식

```md
**원고(Plaintiff)**: Foo Corp.
**피고(Defendant)**: Bar AI Inc.
**소송번호(Case No.)**: 2:25-cv-12345
**소송이유**: AI 모델 학습을 위해 불법으로 데이터셋을 이용
**국가**: 미국
**법원 정보**: U.S. District Court

**관련기사(URL)**: https://example.com/article
**소송 번호 Tracker(URL)**: https://www.courtlistener.com/docket/...

---

### 요약(Summary)
(기사 내용 자동 요약)

### 결론(Conclusion)
(해당 소송에서 핵심이 되는 법적 쟁점 및 가능 시나리오)

### 시사점(Implications)
(다른 AI 기업/연구기관/데이터 거버넌스에 미치는 영향 정리)

---

_자동 수집 시각(KST): 2025-12-05 12:34:56 KST_
```

## 주의 사항 및 한계

- Google Custom Search JSON API 사용량(쿼터/요금)에 유의하세요.
- 본문 파싱과 정보 추출은 휴리스틱/정규식 기반이라 **100% 정확하지 않을 수 있습니다.**
  - 기사에 소송번호·원고·피고·법원 정보가 명시되지 않은 경우 `미상`으로 채워집니다.
  - 필요하다면 특정 국가별 패턴(예: EU 케이스 번호 등)을 더 추가하여 정교화할 수 있습니다.
- 검색 품질을 높이려면 CSE 설정에서:
  - 신뢰할 수 있는 법률/뉴스 도메인 위주로 검색 대상 도메인을 제한하거나
  - 국가·언어 필터를 활용해 보세요.
