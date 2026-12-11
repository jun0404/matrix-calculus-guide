-- Study progress for the guide: one row per signed-in user.
-- Run this once in the Supabase SQL editor (Dashboard > SQL Editor > New query).

create table if not exists public.study_progress (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  done       jsonb not null default '{}'::jsonb,   -- module id -> 1 (finished modules)
  solved     jsonb not null default '{}'::jsonb,   -- problem anchor -> 1 (solved problems)
  spot       jsonb,                                -- last reading position { ch, sec }
  updated_at timestamptz not null default now()
);

alter table public.study_progress enable row level security;

-- Each user can only see and change their own row. The anon role gets nothing.
drop policy if exists "read own progress"   on public.study_progress;
drop policy if exists "insert own progress" on public.study_progress;
drop policy if exists "update own progress" on public.study_progress;
drop policy if exists "delete own progress" on public.study_progress;

create policy "read own progress" on public.study_progress
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "insert own progress" on public.study_progress
  for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "update own progress" on public.study_progress
  for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "delete own progress" on public.study_progress
  for delete to authenticated using ((select auth.uid()) = user_id);

revoke all on public.study_progress from anon;
grant select, insert, update, delete on public.study_progress to authenticated;

-- Keep updated_at current on every write.
create or replace function public.study_progress_touch() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end $$;

drop trigger if exists study_progress_touch on public.study_progress;
create trigger study_progress_touch before insert or update on public.study_progress
  for each row execute function public.study_progress_touch();
