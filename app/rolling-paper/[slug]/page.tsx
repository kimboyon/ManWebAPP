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
