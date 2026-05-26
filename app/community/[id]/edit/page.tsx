import { updatePost } from "@/app/actions/community";
import { PostEditor } from "@/components/PostEditor";
import { createClient } from "@/lib/supabase/server";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";

export default async function EditPost({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const supabase = await createClient();
  const {
    data: { user }
  } = await supabase.auth.getUser();
  if (!user) redirect("/login?message=로그인이 필요합니다.");
  const { data: post } = await supabase.from("posts").select("*").eq("id", id).single();
  if (!post) notFound();
  if (post.author_id !== user.id) redirect(`/board/${id}`);
  const action = updatePost.bind(null, id);

  return (
    <main className="min-h-screen bg-ink px-4 py-8">
      <section className="mx-auto max-w-3xl rounded-md bg-paper p-6 shadow-velvet md:p-10">
        <Link href={`/board/${id}`} className="text-xs tracking-[0.12em] text-gold">
          게시글로 돌아가기
        </Link>
        <h1 className="mt-5 text-4xl font-black text-ink">글 수정</h1>
        <div className="mt-8">
          <PostEditor action={action} post={post} />
        </div>
      </section>
    </main>
  );
}
