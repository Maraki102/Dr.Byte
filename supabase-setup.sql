-- Clement's Bar Shop: Kundenkonten (in Supabase > SQL Editor ausführen)
create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  email text, first_name text, last_name text, company text, phone text,
  street text, zip text, city text, country text, lang text,
  customer_type text not null default 'privat' check (customer_type in ('privat','firma')),
  uid text,                                   -- UID-Nummer (Firmen)
  b2b_approved boolean not null default false, -- Firmenkonto freigegeben (nur ihr setzt das)
  marketing_opt_in boolean not null default false,
  marketing_opt_in_at timestamptz,
  created_at timestamptz not null default now()
);
-- falls die Tabelle schon existiert:
alter table public.profiles add column if not exists customer_type text not null default 'privat';
alter table public.profiles add column if not exists uid text;
alter table public.profiles add column if not exists b2b_approved boolean not null default false;

alter table public.profiles enable row level security;
drop policy if exists "own profile read" on public.profiles;
drop policy if exists "own profile update" on public.profiles;
create policy "own profile read"   on public.profiles for select using (auth.uid() = id);
create policy "own profile update" on public.profiles for update using (auth.uid() = id);
-- Kunden dürfen nur diese Spalten ändern (NICHT customer_type und b2b_approved):
revoke update on public.profiles from authenticated, anon;
grant update (first_name,last_name,company,phone,street,zip,city,country,lang,uid,marketing_opt_in,marketing_opt_in_at)
  on public.profiles to authenticated;

create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
declare m jsonb := new.raw_user_meta_data; mk boolean := coalesce((m->>'marketing_opt_in')::boolean,false);
begin
  insert into public.profiles (id,email,first_name,last_name,company,phone,street,zip,city,country,lang,customer_type,uid,marketing_opt_in,marketing_opt_in_at)
  values (new.id,new.email,m->>'first_name',m->>'last_name',m->>'company',m->>'phone',m->>'street',m->>'zip',m->>'city',m->>'country',m->>'lang',
          case when m->>'customer_type'='firma' then 'firma' else 'privat' end, m->>'uid',
          mk, case when mk then now() end);
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

create table if not exists public.orders (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users on delete cascade default auth.uid(),
  no text, items jsonb, total numeric, vat numeric, customer_type text, method text,
  created_at timestamptz not null default now()
);
alter table public.orders add column if not exists vat numeric;
alter table public.orders add column if not exists customer_type text;
alter table public.orders enable row level security;
drop policy if exists "own orders read" on public.orders;
drop policy if exists "own orders insert" on public.orders;
create policy "own orders read"   on public.orders for select using (auth.uid() = user_id);
create policy "own orders insert" on public.orders for insert with check (auth.uid() = user_id);

-- Firmenkonten, die auf Freigabe warten:
-- select email, company, uid, first_name, last_name, created_at from public.profiles where customer_type='firma' and not b2b_approved;
-- Firmenkonto freigeben (E-Mail anpassen):
-- update public.profiles set b2b_approved = true where email = 'kunde@firma.ch';
-- Liste für Angebote (nur mit Einwilligung):
-- select email, first_name, last_name, company, customer_type, lang from public.profiles where marketing_opt_in;
