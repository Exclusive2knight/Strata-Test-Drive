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

-- ---- voice and video calls between players --------------------------------------------------------------------------------
-- The game connects the two players' browsers directly (WebRTC); these tables only pass the connection details between them
-- (offer, answer, network candidates) and the call's state. No audio or video goes through the database.
create table if not exists public.phone_calls (
  id bigserial primary key,
  from_num text not null,
  to_num text not null,
  video boolean not null default false,
  state text not null default 'ring',          -- ring, up, end
  offer text,
  answer text,
  ended_by text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists phone_calls_to on public.phone_calls (to_num, id);
create index if not exists phone_calls_from on public.phone_calls (from_num, id);
alter table public.phone_calls enable row level security;
revoke all on public.phone_calls from anon, authenticated;

create table if not exists public.phone_ice (
  id bigserial primary key,
  call_id bigint not null references public.phone_calls(id) on delete cascade,
  from_num text not null,
  cand text not null,
  created_at timestamptz not null default now()
);
create index if not exists phone_ice_call on public.phone_ice (call_id, id);
alter table public.phone_ice enable row level security;
revoke all on public.phone_ice from anon, authenticated;

-- ring someone: p_offer is the caller's connection offer
create or replace function public.phone_call_start(p_token text, p_to text, p_offer text, p_video boolean) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines; them phone_lines; t text := ph_norm(p_to); new_id bigint;
begin
  if me is null then raise exception 'Sign in to make calls'; end if;
  select * into mine from phone_lines where player = me;
  if mine is null then raise exception 'You don''t have a phone number yet. Pick a carrier first'; end if;
  if not mine.active then raise exception 'No service: pay your phone bill to call again'; end if;
  if length(t) = 7 then t := '555' || t; end if;
  select * into them from phone_lines where number = t;
  if them is null then raise exception 'The number you have dialed is not in service'; end if;
  if them.number = mine.number then raise exception 'That''s your own number'; end if;
  if length(coalesce(p_offer, '')) < 20 or length(p_offer) > 20000 then raise exception 'Bad call setup'; end if;
  if (select count(*) from phone_calls where from_num = mine.number and created_at > now() - interval '1 minute') >= 6 then
    raise exception 'Too many calls. Wait a minute';
  end if;
  -- old calls that never ended
  update phone_calls set state = 'end', ended_by = 'timeout', updated_at = now()
    where state <> 'end' and (from_num in (mine.number, them.number) or to_num in (mine.number, them.number))
      and ((state = 'ring' and created_at < now() - interval '50 seconds') or updated_at < now() - interval '3 hours');
  if not them.active or exists (select 1 from phone_blocks where owner = them.number and blocked = mine.number) then
    raise exception 'The person you are calling is not available';
  end if;
  if exists (select 1 from phone_calls where state <> 'end' and (from_num = them.number or to_num = them.number)) then
    raise exception 'Busy: they''re on another call';
  end if;
  insert into phone_calls (from_num, to_num, video, offer) values (mine.number, them.number, coalesce(p_video, false), p_offer) returning id into new_id;
  return json_build_object('ok', true, 'id', new_id);
end $$;

-- pick up: p_answer is the answering player's connection answer
create or replace function public.phone_call_answer(p_token text, p_id bigint, p_answer text) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines; c phone_calls;
begin
  select * into mine from phone_lines where player = me;
  if mine is null then raise exception 'No phone number'; end if;
  select * into c from phone_calls where id = p_id;
  if c is null or c.to_num <> mine.number then raise exception 'Call not found'; end if;
  if c.state <> 'ring' then raise exception 'The call has ended'; end if;
  if length(coalesce(p_answer, '')) < 20 or length(p_answer) > 20000 then raise exception 'Bad call setup'; end if;
  update phone_calls set answer = p_answer, state = 'up', updated_at = now() where id = p_id;
  return json_build_object('ok', true);
end $$;

-- hang up or decline
create or replace function public.phone_call_end(p_token text, p_id bigint) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines;
begin
  select * into mine from phone_lines where player = me;
  if mine is null then raise exception 'No phone number'; end if;
  update phone_calls set state = 'end', ended_by = mine.number, updated_at = now()
    where id = p_id and state <> 'end' and (from_num = mine.number or to_num = mine.number);
  return json_build_object('ok', true);
end $$;

-- a network candidate for the other side
create or replace function public.phone_call_ice(p_token text, p_id bigint, p_cand text) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines;
begin
  select * into mine from phone_lines where player = me;
  if mine is null then raise exception 'No phone number'; end if;
  if length(coalesce(p_cand, '')) > 2000 then raise exception 'Bad candidate'; end if;
  if not exists (select 1 from phone_calls where id = p_id and state <> 'end' and (from_num = mine.number or to_num = mine.number)) then return json_build_object('ok', false); end if;
  if (select count(*) from phone_ice where call_id = p_id and from_num = mine.number) >= 60 then return json_build_object('ok', false); end if;
  insert into phone_ice (call_id, from_num, cand) values (p_id, mine.number, p_cand);
  return json_build_object('ok', true);
end $$;

-- your calls that are ringing or live (and ones that just ended), plus the other side's network candidates newer than p_after
create or replace function public.phone_call_poll(p_token text, p_after bigint) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines;
begin
  if me is null then raise exception 'Sign in first'; end if;
  select * into mine from phone_lines where player = me;
  if mine is null then return json_build_object('calls', '[]'::json, 'ice', '[]'::json); end if;
  update phone_calls set state = 'end', ended_by = 'timeout', updated_at = now()
    where state = 'ring' and created_at < now() - interval '50 seconds' and (from_num = mine.number or to_num = mine.number);
  return json_build_object(
    'calls', coalesce((select json_agg(x order by x.id) from (
      select id, from_num, to_num, video, state, offer, answer, ended_by from phone_calls
      where (from_num = mine.number or (to_num = mine.number and mine.active))
        and (state <> 'end' or updated_at > now() - interval '20 seconds')
      order by id desc limit 5) x), '[]'::json),
    'ice', coalesce((select json_agg(y order by y.id) from (
      select i.id, i.call_id, i.cand from phone_ice i join phone_calls c on c.id = i.call_id
      where i.id > coalesce(p_after, 0) and i.from_num <> mine.number and c.state <> 'end'
        and (c.from_num = mine.number or c.to_num = mine.number)
      order by i.id limit 100) y), '[]'::json));
end $$;

grant execute on function public.phone_call_start(text, text, text, boolean), public.phone_call_answer(text, bigint, text),
  public.phone_call_end(text, bigint), public.phone_call_ice(text, bigint, text), public.phone_call_poll(text, bigint) to anon, authenticated;

-- caller ID: the Mission Strata username behind each of these numbers (comma-separated), so texts and calls from other
-- players show their name instead of just the number. Only numbers that have texted or called you, or that you've texted or called.
create or replace function public.phone_names(p_token text, p_nums text) returns json
language plpgsql security definer set search_path = public as $$
declare me uuid := ph_me(p_token); mine phone_lines;
begin
  if me is null then raise exception 'Sign in first'; end if;
  select * into mine from phone_lines where player = me;
  if mine is null then return '{}'::json; end if;
  return coalesce((select json_object_agg(l.number, p.username) from phone_lines l join players p on p.id = l.player
    where l.number = any (select ph_norm(x) from unnest(string_to_array(left(coalesce(p_nums, ''), 2000), ',')) x limit 40)
      and (exists (select 1 from phone_texts t where (t.from_num = l.number and t.to_num = mine.number) or (t.to_num = l.number and t.from_num = mine.number))
        or exists (select 1 from phone_calls c where (c.from_num = l.number and c.to_num = mine.number) or (c.to_num = l.number and c.from_num = mine.number)))), '{}'::json);
end $$;
grant execute on function public.phone_names(text, text) to anon, authenticated;
