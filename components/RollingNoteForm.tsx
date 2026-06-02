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
