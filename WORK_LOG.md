# Velora Web 작업 기록

## 개요

첨부 목업 이미지를 참고해 Next.js App Router, Supabase, Tailwind CSS 기반의 `VELORA` 스타일 웹앱을 구현했다.

구현 범위:

- 랜딩 페이지
- 회원가입 / 로그인 / 로그아웃
- Supabase 기반 게시판 CRUD
- 답글 기능
- 파일 업로드 기능
- 관리자 대시보드
- 방문자 / 가입자 / 게시글 통계
- Vercel 프로덕션 배포
- GitHub private repository 생성 및 push

## 주요 기술

- Next.js 15 App Router
- React 19
- TypeScript
- Tailwind CSS
- Supabase Auth, Database, Storage
- Recharts
- Lucide React
- Vercel
- GitHub CLI

## 주요 URL

GitHub repository:

https://github.com/kimboyon/velora-web

Vercel production deployment:

https://velora-web-nine.vercel.app

로컬 개발 서버:

http://localhost:3000

Supabase project:

https://wtvfcvnyyifnwcbfozra.supabase.co

## 구현된 라우트

- `/` - Velora 랜딩 페이지
- `/login` - 로그인 페이지
- `/signup` - 회원가입 페이지
- `/auth/callback` - Supabase OAuth 콜백
- `/community` - 커뮤니티 게시판 목록
- `/community/new` - 게시글 작성
- `/community/[id]` - 게시글 상세 / 답글
- `/community/[id]/edit` - 게시글 수정
- `/admin` - 관리자 대시보드

## Supabase 작업

기존 Supabase 프로젝트 `wtvfcvnyyifnwcbfozra`를 사용했다.

생성된 테이블:

- `profiles`
- `posts`
- `replies`
- `attachments`
- `page_views`

생성된 Storage bucket:

- `board-attachments`

적용 내용:

- Auth 신규 유저 생성 시 `profiles` 자동 생성 trigger 추가
- 게시글, 답글, 첨부파일, 방문 기록용 RLS policy 추가
- 작성자 본인만 글 수정/삭제 가능
- 로그인 사용자는 답글 작성 가능
- 파일 업로드는 로그인 사용자만 가능
- Supabase security advisor 확인 후 warning 제거
- 마이그레이션 파일 저장: `supabase/migrations/202605070001_create_velora_app_schema.sql`

## 인증 처리

초기에는 Google OAuth를 실제 Supabase Provider로 연결했으나, Provider가 활성화되어 있지 않아 바로 테스트할 수 있도록 개발용 흐름으로 변경했다.

현재 동작:

- 이메일/비밀번호 로그인 시 계정이 없으면 자동 생성 후 로그인
- `G` 버튼 클릭 시 개발용 관리자 계정으로 바로 로그인
- 관리자 권한은 `.env.local`의 `ADMIN_EMAILS` 기준으로 확인

관리자 이메일:

```env
ADMIN_EMAILS=visiondesignerforyou@gmail.com
```

주의:

- 실제 운영 전에는 자동 계정 생성과 데모 Google 버튼 흐름을 제거하고 Supabase Google Provider를 정식 설정하는 것이 좋다.
- `SUPABASE_SERVICE_ROLE_KEY`는 서버 전용으로만 사용해야 하며, 절대 `NEXT_PUBLIC_` prefix를 붙이면 안 된다.

## 환경 변수

로컬 `.env.local`에 설정한 항목:

```env
NEXT_PUBLIC_SUPABASE_URL=https://wtvfcvnyyifnwcbfozra.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=<anon-key>
SUPABASE_SERVICE_ROLE_KEY=<service-role-key>
SUPABASE_REST_URL=https://wtvfcvnyyifnwcbfozra.supabase.co/rest/v1/
ADMIN_EMAILS=visiondesignerforyou@gmail.com
```

배포용 예시는 `.env.example`에 저장했다.

## Vercel 작업

Vercel CLI 로그인 후 프로젝트를 생성/연결했다.

Vercel project:

```text
boyonkims-projects/velora-web
```

프로덕션 배포 완료:

```text
https://velora-web-nine.vercel.app
```

배포 시 Supabase 관련 환경 변수를 build/runtime env로 전달했다.

## GitHub 작업

GitHub CLI가 설치되어 있지 않아 `winget`으로 설치했다.

설치된 GitHub CLI:

```text
GitHub CLI 2.92.0
```

GitHub device login 승인 후 private repository를 생성하고 push했다.

Repository:

```text
https://github.com/kimboyon/velora-web
```

생성한 주요 commit:

```text
841799b Initial Velora web app
c9b7f9d Ignore Vercel project metadata
```

현재 git 상태:

```text
main...origin/main
```

## 빌드 검증

로컬에서 프로덕션 빌드를 실행했고 최종 통과했다.

```bash
npm run build
```

Vercel 배포 중에도 원격 빌드가 성공했다.

## 로컬 실행 방법

```powershell
cd "C:\Users\sec\Desktop\Project\First Web"
npm install
npm run dev
```

브라우저에서 접속:

```text
http://localhost:3000
```

## 주요 파일

- `app/page.tsx` - 랜딩 페이지
- `app/login/page.tsx` - 로그인 페이지
- `app/signup/page.tsx` - 회원가입 페이지
- `app/community/page.tsx` - 게시판 목록
- `app/community/[id]/page.tsx` - 게시글 상세 / 답글
- `app/admin/page.tsx` - 관리자 대시보드
- `app/actions/auth.ts` - 인증 server actions
- `app/actions/community.ts` - 게시판 server actions
- `lib/supabase/server.ts` - Supabase 서버 클라이언트
- `lib/supabase/browser.ts` - Supabase 브라우저 클라이언트
- `components/PostEditor.tsx` - 글 작성 / 파일 업로드 폼
- `components/AdminCharts.tsx` - 관리자 차트
- `supabase/migrations/202605070001_create_velora_app_schema.sql` - DB 마이그레이션

## 남은 권장 작업

- 운영 전 Google OAuth Provider 정식 활성화
- 개발용 자동 계정 생성 제거
- `service_role` key 회전 또는 Vercel 환경 변수 관리 화면에서만 보관
- 커스텀 도메인 연결
- 게시판 검색/필터 강화
- 관리자 페이지에 실제 기간 필터 추가
- 사용자 role 기반 관리자 권한으로 확장
