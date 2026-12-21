-- Mission Strata phone service: every signed-in player can get their own in-game phone number from a carrier,
-- text other players by number, and get texts while they're offline (they arrive the next time the game is open).
-- Numbers use the (555) area code, which isn't a real one, so they never belong to a real person.
-- Run this in the Supabase SQL editor. Safe to run more than once.

create table if not exists public.phone_lines (
  player uuid primary key references public.players(id) on delete cascade,
  number text not null unique,
  carrier text not null,
  plan text not null,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.phone_lines enable row level security;
revoke all on public.phone_lines from anon, authenticated;

create table if not exists public.phone_texts (
  id bigserial primary key,
  from_num text not null,
  to_num text not null,
  body text not null,
  created_at timestamptz not null default now(),
  read boolean not null default false
);
create index if not exists phone_texts_to on public.phone_texts (to_num, id);
create index if not exists phone_texts_from on public.phone_texts (from_num, id);
alter table public.phone_texts enable row level security;
revoke all on public.phone_texts from anon, authenticated;

create table if not exists public.phone_blocks (
  owner text not null, blocked text not null,
  created_at timestamptz not null default now(),
  primary key (owner, blocked)
);
alter table public.phone_blocks enable row level security;
revoke all on public.phone_blocks from anon, authenticated;

-- the signed-in player behind a token (banned players get nothing)
create or replace function public.ph_me(p_token text) returns uuid
language sql stable security definer set search_path = public as $$
  select id from players where token = p_token and not banned;
$$;

-- digits only, so "(555) 201-4417", "555-201-4417" and "5552014417" are the same number
create or replace function public.ph_norm(p text) returns text
language sql immutable as $$ select regexp_replace(coalesce(p, ''), '\D', '', 'g'); $$;

-- your line: number, carrier, plan, active (null if you don't have one)
create or replace function public.phone_line(p_token text) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); r phone_lines;
begin
  if me is null then raise exception 'Sign in to use your phone number'; end if;
  select * into r from phone_lines where player = me;
  if r is null then return null; end if;
  return json_build_object('number', r.number, 'carrier', r.carrier, 'plan', r.plan, 'active', r.active);
end $$;

-- sign up with a carrier, switch carrier or plan (you keep your number), or turn service on/off when the bill is or isn't paid
create or replace function public.phone_set(p_token text, p_carrier text, p_plan text, p_active boolean) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); n text; tries int := 0;
begin
  if me is null then raise exception 'Sign in to get a phone number'; end if;
  if p_carrier is null or length(trim(p_carrier)) = 0 or length(p_carrier) > 30 or length(coalesce(p_plan, '')) > 30 then raise exception 'Pick a carrier and plan'; end if;
  if exists (select 1 from phone_lines where player = me) then
    update phone_lines set carrier = p_carrier, plan = coalesce(p_plan, plan), active = coalesce(p_active, active), updated_at = now() where player = me;
  else
    loop
      n := '555' || (2 + floor(random() * 8))::int || lpad(floor(random() * 1000000)::int::text, 6, '0');
      exit when not exists (select 1 from phone_lines where number = n);
      tries := tries + 1; if tries > 50 then raise exception 'No numbers free right now. Try again'; end if;
    end loop;
    insert into phone_lines (player, number, carrier, plan, active) values (me, n, p_carrier, coalesce(p_plan, ''), coalesce(p_active, true));
  end if;
  return phone_line(p_token);
end $$;

-- give up your number (it can go to someone else later)
create or replace function public.phone_cancel(p_token text) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token);
begin
  if me is null then raise exception 'Sign in first'; end if;
  delete from phone_lines where player = me;
  return json_build_object('ok', true);
end $$;

-- text a number. Your service has to be on; the other player gets it even if they're offline.
-- At most 20 texts a minute and 300 a day; 500 characters each.
create or replace function public.phone_send(p_token text, p_to text, p_body text) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines; them phone_lines; b text := left(trim(coalesce(p_body, '')), 500); t text := ph_norm(p_to); new_id bigint;
begin
  if me is null then raise exception 'Sign in to send texts'; end if;
  select * into mine from phone_lines where player = me;
  if mine is null then raise exception 'You don''t have a phone number yet. Pick a carrier first'; end if;
  if not mine.active then raise exception 'No service: pay your phone bill to text again'; end if;
  if length(b) = 0 then raise exception 'Type a message'; end if;
  if length(t) = 7 then t := '555' || t; end if;
  select * into them from phone_lines where number = t;
  if them is null then raise exception 'The number you have dialed is not in service'; end if;
  if them.number = mine.number then raise exception 'That''s your own number'; end if;
  if (select count(*) from phone_texts where from_num = mine.number and created_at > now() - interval '1 minute') >= 20
     or (select count(*) from phone_texts where from_num = mine.number and created_at > now() - interval '1 day') >= 300 then
    raise exception 'You''re sending too many texts. Wait a bit';
  end if;
  insert into phone_texts (from_num, to_num, body) values (mine.number, them.number, b) returning id into new_id;
  -- blocked senders think it went through, but the other player never sees it
  if exists (select 1 from phone_blocks where owner = them.number and blocked = mine.number) then
    update phone_texts set read = true, to_num = '-' || them.number where id = new_id;
  end if;
  return json_build_object('ok', true, 'id', new_id);
end $$;

-- your texts (sent and received) newer than p_after, oldest first; texts sent to you while your service is off wait until it's back on
create or replace function public.phone_inbox(p_token text, p_after bigint) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines;
begin
  if me is null then raise exception 'Sign in first'; end if;
  select * into mine from phone_lines where player = me;
  if mine is null then return '[]'::json; end if;
  return coalesce((select json_agg(x order by x.id) from (
    select id, from_num, to_num, body, created_at, read from phone_texts
    where id > coalesce(p_after, 0) and (from_num = mine.number or (to_num = mine.number and mine.active))
    order by id limit 300) x), '[]'::json);
end $$;

create or replace function public.phone_read(p_token text, p_upto bigint) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines;
begin
  select * into mine from phone_lines where player = me;
  if mine is null then return json_build_object('ok', false); end if;
  update phone_texts set read = true where to_num = mine.number and id <= p_upto and not read;
  return json_build_object('ok', true);
end $$;

create or replace function public.phone_block(p_token text, p_num text, p_on boolean) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines; n text := ph_norm(p_num);
begin
  select * into mine from phone_lines where player = me;
  if mine is null then raise exception 'You don''t have a phone number'; end if;
  if p_on then insert into phone_blocks (owner, blocked) values (mine.number, n) on conflict do nothing;
  else delete from phone_blocks where owner = mine.number and blocked = n; end if;
  return json_build_object('ok', true);
end $$;

grant execute on function public.phone_line(text), public.phone_set(text, text, text, boolean), public.phone_cancel(text),
  public.phone_send(text, text, text), public.phone_inbox(text, bigint), public.phone_read(text, bigint),
  public.phone_block(text, text, boolean) to anon, authenticated;
revoke execute on function public.ph_me(text) from anon, authenticated;

-- keep the texts table small: drop texts older than 60 days (needs the pg_cron extension; skip if you don't have it)
-- select cron.schedule('phone-texts-cleanup', '17 4 * * *', $$delete from public.phone_texts where created_at < now() - interval '60 days'$$);
