-- Run in Supabase SQL Editor.
create table if not exists public.site_content(id integer primary key default 1 check(id=1),content jsonb not null,updated_at timestamptz not null default now());
alter table public.site_content enable row level security;
create policy "Public can read website content" on public.site_content for select to anon,authenticated using(true);
create policy "Admin can manage website content" on public.site_content for all to authenticated using((auth.jwt()->'app_metadata'->>'role')='admin') with check((auth.jwt()->'app_metadata'->>'role')='admin');
create table if not exists public.booking_requests(id bigint generated always as identity primary key,name text not null,phone text not null,date date,guests integer not null default 2,type text not null default 'Room booking',message text,status text not null default 'new' check(status in('new','contacted','confirmed','cancelled')),created_at timestamptz not null default now());
alter table public.booking_requests enable row level security;
create policy "Visitors can submit booking requests" on public.booking_requests for insert to anon,authenticated with check(length(trim(name))>0 and length(trim(phone))>0 and guests between 1 and 30);
create policy "Admins can manage booking requests" on public.booking_requests for all to authenticated using((auth.jwt()->'app_metadata'->>'role')='admin') with check((auth.jwt()->'app_metadata'->>'role')='admin');
grant select on public.site_content to anon,authenticated;
grant insert on public.booking_requests to anon,authenticated;
grant select,update,delete on public.booking_requests to authenticated;
grant usage,select on sequence public.booking_requests_id_seq to authenticated;
-- Create an Auth user, then set app_metadata to {"role":"admin"} in Supabase.
-- Never put service_role/secret keys in frontend code.
