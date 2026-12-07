-- Clement's Bar Shop: Kundenkonten (in Supabase > SQL Editor ausführen)
create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  email text, first_name text, last_name text, company text, phone text,
  street text, zip text, city text, country text, lang text,
  marketing_opt_in boolean not null default false,
  marketing_opt_in_at timestamptz,
  created_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
create policy "own profile read"   on public.profiles for select using (auth.uid() = id);
create policy "own profile update" on public.profiles for update using (auth.uid() = id);

create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
declare m jsonb := new.raw_user_meta_data;
begin
  insert into public.profiles (id,email,first_name,last_name,company,phone,street,zip,city,country,lang,marketing_opt_in,marketing_opt_in_at)
  values (new.id,new.email,m->>'first_name',m->>'last_name',m->>'company',m->>'phone',m->>'street',m->>'zip',m->>'city',m->>'country',m->>'lang',
          coalesce((m->>'marketing_opt_in')::boolean,false),
          case when coalesce((m->>'marketing_opt_in')::boolean,false) then now() end);
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

create table if not exists public.orders (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users on delete cascade default auth.uid(),
  no text, items jsonb, total numeric, method text,
  created_at timestamptz not null default now()
);
alter table public.orders enable row level security;
create policy "own orders read"   on public.orders for select using (auth.uid() = user_id);
create policy "own orders insert" on public.orders for insert with check (auth.uid() = user_id);

-- Liste für Angebote (nur mit Einwilligung):
-- select email, first_name, last_name, company, lang from public.profiles where marketing_opt_in;
