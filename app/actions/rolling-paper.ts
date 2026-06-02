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
