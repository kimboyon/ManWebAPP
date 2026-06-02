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
