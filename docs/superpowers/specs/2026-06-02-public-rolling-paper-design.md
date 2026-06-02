# Public Rolling Paper Design

## Goal

Build a public online rolling paper for lecture impressions and reviews. A lecturer can share a link, and students can open it without signing in, enter a nickname and short message, choose a post-it color, and see their note appear on a warm post-it wall.

## Scope

The first version focuses on one public rolling paper experience:

- Public page at `/rolling-paper/[slug]`
- Anonymous note submission with nickname, message, and color
- Post-it wall layout for existing notes
- Empty state when no notes exist
- Server-side validation and error handling
- Supabase schema for rolling paper rooms and notes

Out of scope for the first version:

- Password-protected rooms
- Moderation dashboard
- Deleting or hiding individual notes
- Realtime subscriptions
- File or image uploads
- Like/reaction counts

## User Experience

The page uses the approved "post-it wall" direction. The first viewport should clearly show the lecture or rolling paper title, a short instruction, total note count, and the note wall. The writing form should be visible without sending users to a separate page.

The form includes:

- Nickname input
- Message textarea
- Color swatches
- Submit button

After a note is submitted, the page refreshes or revalidates so the new note appears in the wall. The newest notes should be easy to notice through ordering and visual treatment, but the page should still feel like a casual wall rather than a strict feed.

## Architecture

Use the existing Next.js App Router and Supabase setup.

New route:

- `app/rolling-paper/[slug]/page.tsx`

New server action module:

- `app/actions/rolling-paper.ts`

New component, if helpful:

- `components/RollingNoteForm.tsx`

New migration:

- Create with `supabase migration new create_rolling_papers`, then place the rolling paper schema in the generated file.

The page reads public rolling paper data using the existing Supabase server client. Note creation uses a server action and the existing admin Supabase client so anonymous browser users do not write directly to the database. The server action validates all user input before inserting.

## Data Model

`rolling_papers`

- `id uuid primary key default gen_random_uuid()`
- `slug text unique not null`
- `title text not null`
- `description text`
- `created_at timestamptz not null default now()`
- `updated_at timestamptz not null default now()`

`rolling_notes`

- `id uuid primary key default gen_random_uuid()`
- `paper_id uuid not null references public.rolling_papers(id) on delete cascade`
- `nickname text not null`
- `message text not null`
- `color text not null`
- `created_at timestamptz not null default now()`

Validation rules:

- `slug`: 2-80 URL-safe characters
- `title`: 2-120 characters
- `nickname`: 1-24 characters
- `message`: 2-500 characters
- `color`: one of a fixed set, such as `yellow`, `pink`, `green`, `blue`, `lavender`

Seed one example rolling paper so the route is immediately usable in local development, for example `lecture-review`.

## Security And Privacy

Enable RLS on both tables. Public users may read rolling papers and notes. Inserts for notes should go through the server action with the service role key, not through broad anonymous insert policies.

The server action must:

- Trim input
- Enforce length limits
- Reject unknown color values
- Store only nickname, message, color, and target paper
- Avoid trusting any client-provided `paper_id` when a slug is available

No IP address, browser fingerprint, or user account data is stored in the first version.

## Error Handling

If the slug does not exist, show a simple not-found state.

If validation fails, redirect or re-render with a concise Korean error message. If insertion fails, show a generic retry message rather than exposing database internals.

If there are no notes, show an inviting empty wall state with a prompt to write the first note.

## Visual Design

The visual tone should be warm and direct. Use a light paper background, dark readable text, and varied post-it colors. Cards should keep small radii consistent with the current project. The post-it wall can use subtle rotation values derived from index so it feels organic without causing layout instability.

The interface should work on mobile first:

- Single-column layout on mobile
- Two-column layout on larger screens, with the form beside or below the wall depending on available space
- No text overlap
- Stable post-it dimensions with responsive grid constraints

## Verification

Run:

- `npm run lint`
- Local browser flow: open `/rolling-paper/lecture-review`, submit a valid note, confirm it appears
- Validation flow: submit empty or too-long fields and confirm errors are handled

If a local Supabase database is not available, verify the TypeScript and UI path, then clearly report that database execution still needs Supabase migration/application.
