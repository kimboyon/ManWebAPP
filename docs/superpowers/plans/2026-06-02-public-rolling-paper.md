# Public Rolling Paper Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a public lecture-review rolling paper where anyone with the link can write a nickname, message, and post-it color without signing in.

**Architecture:** Add two Supabase tables for rolling paper rooms and notes, with public read policies and server-action-only anonymous writes through the existing admin client. Add a dynamic App Router page that reads by slug, renders a post-it wall, and submits validated notes through a focused form component.

**Tech Stack:** Next.js App Router, React 19, Server Actions, Supabase Postgres/RLS, Tailwind CSS, lucide-react.

---

## File Structure

- Create `supabase/migrations/202606020001_create_rolling_papers.sql`: schema, RLS policies, indexes, and a seed rolling paper.
- Create `app/actions/rolling-paper.ts`: server action validation and note insertion.
- Create `components/RollingNoteForm.tsx`: client form with color swatches, pending state, and validation message display.
- Create `app/rolling-paper/[slug]/page.tsx`: public route that loads the paper and notes, renders the post-it wall, and wires the server action.
- Modify `lib/types.ts`: add `RollingPaper` and `RollingNote` types.

---

### Task 1: Supabase Schema

**Files:**
- Create: `supabase/migrations/202606020001_create_rolling_papers.sql`

- [ ] **Step 1: Add rolling paper tables, constraints, policies, indexes, and seed data**

```sql
create table if not exists public.rolling_papers (
  id uuid primary key default gen_random_uuid(),
  slug text unique not null check (slug ~ '^[a-z0-9][a-z0-9-]{1,79}$'),
  title text not null check (char_length(title) between 2 and 120),
  description text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.rolling_notes (
  id uuid primary key default gen_random_uuid(),
  paper_id uuid not null references public.rolling_papers(id) on delete cascade,
  nickname text not null check (char_length(nickname) between 1 and 24),
  message text not null check (char_length(message) between 2 and 500),
  color text not null check (color in ('yellow', 'pink', 'green', 'blue', 'lavender')),
  created_at timestamptz not null default now()
);

drop trigger if exists rolling_papers_set_updated_at on public.rolling_papers;
create trigger rolling_papers_set_updated_at
before update on public.rolling_papers
for each row execute function public.set_updated_at();

alter table public.rolling_papers enable row level security;
alter table public.rolling_notes enable row level security;

drop policy if exists "rolling papers public readable" on public.rolling_papers;
create policy "rolling papers public readable"
on public.rolling_papers for select to anon, authenticated using (true);

drop policy if exists "rolling notes public readable" on public.rolling_notes;
create policy "rolling notes public readable"
on public.rolling_notes for select to anon, authenticated using (true);

create index if not exists rolling_papers_slug_idx on public.rolling_papers(slug);
create index if not exists rolling_notes_paper_created_idx on public.rolling_notes(paper_id, created_at desc);

insert into public.rolling_papers (slug, title, description)
values (
  'lecture-review',
  '강의 소감 롤링페이퍼',
  '오늘 강의에서 좋았던 점, 기억에 남는 장면, 강사님께 전하고 싶은 말을 포스트잇으로 남겨주세요.'
)
on conflict (slug) do update
set title = excluded.title,
    description = excluded.description;
```

- [ ] **Step 2: Verify schema file exists**

Run: `Test-Path supabase\migrations\202606020001_create_rolling_papers.sql`

Expected: `True`

---

### Task 2: Shared Types

**Files:**
- Modify: `lib/types.ts`

- [ ] **Step 1: Add rolling paper types**

```ts
export type RollingPaper = {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  created_at: string;
  updated_at: string;
};

export type RollingNoteColor = "yellow" | "pink" | "green" | "blue" | "lavender";

export type RollingNote = {
  id: string;
  paper_id: string;
  nickname: string;
  message: string;
  color: RollingNoteColor;
  created_at: string;
};
```

- [ ] **Step 2: Run lint after type edit**

Run: `npm run lint`

Expected: lint completes without type or syntax errors.

---

### Task 3: Server Action

**Files:**
- Create: `app/actions/rolling-paper.ts`

- [ ] **Step 1: Implement validated anonymous note creation**

```ts
"use server";

import { createAdminClient } from "@/lib/supabase/server";
import type { RollingNoteColor } from "@/lib/types";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

const allowedColors: RollingNoteColor[] = ["yellow", "pink", "green", "blue", "lavender"];

function clean(value: FormDataEntryValue | null) {
  return String(value ?? "").trim();
}

function errorPath(slug: string, message: string) {
  return `/rolling-paper/${encodeURIComponent(slug)}?message=${encodeURIComponent(message)}`;
}

export async function createRollingNote(slug: string, formData: FormData) {
  const safeSlug = slug.trim();
  const nickname = clean(formData.get("nickname"));
  const message = clean(formData.get("message"));
  const color = clean(formData.get("color")) as RollingNoteColor;

  if (!/^[a-z0-9][a-z0-9-]{1,79}$/.test(safeSlug)) {
    redirect("/rolling-paper/lecture-review?message=잘못된 롤링페이퍼 주소입니다.");
  }

  if (nickname.length < 1 || nickname.length > 24) {
    redirect(errorPath(safeSlug, "닉네임은 1~24자로 입력해주세요."));
  }

  if (message.length < 2 || message.length > 500) {
    redirect(errorPath(safeSlug, "후기는 2~500자로 입력해주세요."));
  }

  if (!allowedColors.includes(color)) {
    redirect(errorPath(safeSlug, "포스트잇 색상을 다시 선택해주세요."));
  }

  const supabase = createAdminClient();
  const { data: paper, error: paperError } = await supabase
    .from("rolling_papers")
    .select("id")
    .eq("slug", safeSlug)
    .single();

  if (paperError || !paper) {
    redirect("/rolling-paper/lecture-review?message=롤링페이퍼를 찾지 못했습니다.");
  }

  const { error } = await supabase.from("rolling_notes").insert({
    paper_id: paper.id,
    nickname,
    message,
    color,
  });

  if (error) {
    redirect(errorPath(safeSlug, "후기를 저장하지 못했습니다. 잠시 후 다시 시도해주세요."));
  }

  revalidatePath(`/rolling-paper/${safeSlug}`);
  redirect(`/rolling-paper/${safeSlug}?message=${encodeURIComponent("포스트잇이 붙었습니다.")}`);
}
```

- [ ] **Step 2: Run lint after server action**

Run: `npm run lint`

Expected: lint completes without import, type, or server action errors.

---

### Task 4: Note Form Component

**Files:**
- Create: `components/RollingNoteForm.tsx`

- [ ] **Step 1: Build the post-it note form**

```tsx
"use client";

import type { RollingNoteColor } from "@/lib/types";
import { Send, Sparkles } from "lucide-react";
import { useFormStatus } from "react-dom";

const colorOptions: { value: RollingNoteColor; label: string; className: string }[] = [
  { value: "yellow", label: "노랑", className: "bg-[#fff29b]" },
  { value: "pink", label: "분홍", className: "bg-[#ffd1dc]" },
  { value: "green", label: "연두", className: "bg-[#c9f2d1]" },
  { value: "blue", label: "하늘", className: "bg-[#d8e8ff]" },
  { value: "lavender", label: "보라", className: "bg-[#e8ddff]" },
];

function SubmitButton() {
  const { pending } = useFormStatus();

  return (
    <button
      type="submit"
      disabled={pending}
      className="inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-[6px] bg-black px-4 text-sm font-black text-white transition hover:bg-[#333] disabled:cursor-not-allowed disabled:bg-black/35"
    >
      <Send size={16} />
      {pending ? "붙이는 중" : "포스트잇 붙이기"}
    </button>
  );
}

export function RollingNoteForm({
  action,
}: {
  action: (formData: FormData) => void | Promise<void>;
}) {
  return (
    <form action={action} className="rounded-[6px] border border-black/10 bg-white p-4 shadow-[0_18px_60px_rgba(0,0,0,0.08)] sm:p-5">
      <div className="flex items-center gap-2 text-sm font-black text-black">
        <Sparkles size={17} className="text-[#b48948]" />
        소감 남기기
      </div>

      <label className="mt-5 block">
        <span className="text-xs font-extrabold text-black/65">닉네임</span>
        <input
          name="nickname"
          maxLength={24}
          required
          placeholder="예: 익명의 수강생"
          className="mt-2 h-12 w-full rounded-[6px] border border-black/10 bg-[#fbfaf7] px-3 text-sm font-bold text-black outline-none transition placeholder:text-black/30 focus:border-black focus:ring-4 focus:ring-black/5"
        />
      </label>

      <label className="mt-4 block">
        <span className="text-xs font-extrabold text-black/65">강의 소감</span>
        <textarea
          name="message"
          minLength={2}
          maxLength={500}
          required
          placeholder="좋았던 점, 기억에 남은 내용, 강사님께 전하고 싶은 말을 남겨주세요."
          className="mt-2 min-h-36 w-full resize-none rounded-[6px] border border-black/10 bg-[#fbfaf7] p-3 text-sm leading-6 text-black outline-none transition placeholder:text-black/30 focus:border-black focus:ring-4 focus:ring-black/5"
        />
      </label>

      <fieldset className="mt-4">
        <legend className="text-xs font-extrabold text-black/65">포스트잇 색상</legend>
        <div className="mt-2 grid grid-cols-5 gap-2">
          {colorOptions.map((option, index) => (
            <label key={option.value} className="group relative">
              <input className="peer sr-only" type="radio" name="color" value={option.value} defaultChecked={index === 0} />
              <span
                className={`flex aspect-square items-center justify-center rounded-[6px] border border-black/10 text-[11px] font-black text-black/60 ring-0 transition peer-checked:border-black peer-checked:ring-4 peer-checked:ring-black/10 ${option.className}`}
              >
                {option.label}
              </span>
            </label>
          ))}
        </div>
      </fieldset>

      <div className="mt-5">
        <SubmitButton />
      </div>
    </form>
  );
}
```

- [ ] **Step 2: Run lint after component**

Run: `npm run lint`

Expected: lint completes without React hook or JSX errors.

---

### Task 5: Public Rolling Paper Page

**Files:**
- Create: `app/rolling-paper/[slug]/page.tsx`

- [ ] **Step 1: Build public page and post-it wall**

```tsx
import { createRollingNote } from "@/app/actions/rolling-paper";
import { RollingNoteForm } from "@/components/RollingNoteForm";
import { createClient } from "@/lib/supabase/server";
import type { RollingNote, RollingNoteColor, RollingPaper } from "@/lib/types";
import { MessageSquareText, StickyNote } from "lucide-react";
import Link from "next/link";
import { notFound } from "next/navigation";

const noteStyles: Record<RollingNoteColor, string> = {
  yellow: "bg-[#fff29b]",
  pink: "bg-[#ffd1dc]",
  green: "bg-[#c9f2d1]",
  blue: "bg-[#d8e8ff]",
  lavender: "bg-[#e8ddff]",
};

const rotations = ["-rotate-1", "rotate-1", "rotate-0", "rotate-[1.5deg]", "-rotate-[1.5deg]"];

function formatDate(value: string) {
  return new Intl.DateTimeFormat("ko-KR", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(value));
}

export default async function RollingPaperPage({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Promise<{ message?: string }>;
}) {
  const { slug } = await params;
  const { message } = await searchParams;
  const supabase = await createClient();
  const { data: paper } = await supabase.from("rolling_papers").select("*").eq("slug", slug).single();

  if (!paper) notFound();

  const { data: notes } = await supabase
    .from("rolling_notes")
    .select("*")
    .eq("paper_id", paper.id)
    .order("created_at", { ascending: false });

  const typedPaper = paper as RollingPaper;
  const typedNotes = (notes ?? []) as RollingNote[];
  const createForPaper = createRollingNote.bind(null, typedPaper.slug);

  return (
    <main className="min-h-screen bg-[#f6f4ef] text-black">
      <section className="mx-auto grid min-h-screen w-full max-w-7xl gap-6 px-4 py-5 sm:px-6 lg:grid-cols-[1fr_360px] lg:px-8 lg:py-8">
        <div className="flex min-w-0 flex-col rounded-[6px] border border-black/10 bg-[#fffaf0] shadow-[0_24px_80px_rgba(0,0,0,0.12)]">
          <header className="border-b border-black/10 px-5 py-5 sm:px-7">
            <Link href="/" className="text-xs font-black uppercase tracking-[0.18em] text-[#b48948]">
              EMOTRANS
            </Link>
            <div className="mt-4 flex flex-wrap items-end justify-between gap-4">
              <div>
                <h1 className="text-4xl font-black leading-tight tracking-normal sm:text-5xl">{typedPaper.title}</h1>
                {typedPaper.description ? <p className="mt-3 max-w-2xl text-sm leading-6 text-black/58">{typedPaper.description}</p> : null}
              </div>
              <div className="inline-flex items-center gap-2 rounded-full bg-black px-4 py-2 text-sm font-black text-white">
                <StickyNote size={16} />
                {typedNotes.length}개
              </div>
            </div>
            {message ? (
              <p className="mt-4 rounded-[6px] border border-black/10 bg-white px-3 py-2 text-sm font-bold text-black/65">{message}</p>
            ) : null}
          </header>

          <div className="flex-1 p-4 sm:p-6">
            {typedNotes.length ? (
              <div className="grid auto-rows-fr grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {typedNotes.map((note, index) => (
                  <article
                    key={note.id}
                    className={`flex min-h-48 flex-col justify-between rounded-[6px] border border-black/10 p-4 shadow-[0_10px_30px_rgba(0,0,0,0.08)] transition hover:-translate-y-1 ${noteStyles[note.color]} ${rotations[index % rotations.length]}`}
                  >
                    <p className="whitespace-pre-wrap break-words text-sm font-bold leading-7 text-black/72">{note.message}</p>
                    <footer className="mt-5 border-t border-black/10 pt-3">
                      <p className="truncate text-sm font-black text-black">{note.nickname}</p>
                      <p className="mt-1 text-xs font-bold text-black/40">{formatDate(note.created_at)}</p>
                    </footer>
                  </article>
                ))}
              </div>
            ) : (
              <div className="flex min-h-[420px] flex-col items-center justify-center rounded-[6px] border border-dashed border-black/20 bg-white/45 px-4 text-center">
                <MessageSquareText size={34} className="text-[#b48948]" />
                <h2 className="mt-4 text-2xl font-black">첫 번째 포스트잇을 붙여주세요.</h2>
                <p className="mt-2 max-w-sm text-sm leading-6 text-black/52">좋았던 점, 기억에 남은 문장, 다음 강의에 바라는 점까지 편하게 남길 수 있어요.</p>
              </div>
            )}
          </div>
        </div>

        <aside className="lg:sticky lg:top-8 lg:h-fit">
          <RollingNoteForm action={createForPaper} />
        </aside>
      </section>
    </main>
  );
}
```

- [ ] **Step 2: Run lint after page**

Run: `npm run lint`

Expected: lint completes without route typing or JSX errors.

---

### Task 6: End-to-End Verification

**Files:**
- Verify: all files above

- [ ] **Step 1: Run full lint**

Run: `npm run lint`

Expected: lint completes successfully.

- [ ] **Step 2: Start local dev server**

Run: `npm run dev`

Expected: Next.js starts and prints a local URL.

- [ ] **Step 3: Browser-check the route**

Open: `http://localhost:3000/rolling-paper/lecture-review`

Expected: page renders the rolling paper title, post-it wall area, and note form. If Supabase migration has not been applied, report the missing database setup clearly.

- [ ] **Step 4: Submit a note**

Use nickname `수강생` and message `실습이 많아서 바로 써볼 수 있었어요.`

Expected: after submit, the page returns to `/rolling-paper/lecture-review?message=...` and the new post-it appears.
