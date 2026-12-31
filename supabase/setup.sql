-- Broom: one cloud save per player. Paste into Supabase > SQL Editor > Run.
create table if not exists public.saves (
  user_id uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  data jsonb not null check (pg_column_size(data) < 200000),
  updated_at timestamptz not null default now()
);
alter table public.saves enable row level security;
revoke all on public.saves from anon;
grant select, insert, update, delete on public.saves to authenticated;

-- each signed-in player can see and change only their own row
drop policy if exists "own save" on public.saves;
create policy "own save" on public.saves for all to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

create or replace function public.touch_save() returns trigger language plpgsql set search_path = '' as
$$ begin new.updated_at := now(); return new; end $$;
drop trigger if exists touch_save on public.saves;
create trigger touch_save before update on public.saves for each row execute function public.touch_save();
