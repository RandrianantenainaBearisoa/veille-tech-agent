import os

from dotenv import load_dotenv

load_dotenv()
DB_AUTH_UID = os.getenv("DB_AUTH_UID")

enable_rls_sql_script = """
alter table public.admindevice ENABLE row LEVEL SECURITY;
alter table public.category ENABLE row LEVEL SECURITY;
alter table public.feed ENABLE row LEVEL SECURITY;
alter table public.post ENABLE row LEVEL SECURITY;
alter table public.postcategory ENABLE row LEVEL SECURITY;
alter table public.publication ENABLE row LEVEL SECURITY;

grant USAGE on SCHEMA public to authenticated;
"""

script_list = [enable_rls_sql_script]

policies_admindevice = f"""
create policy "client_admindevice" on public.admindevice for all to authenticated using (can_access_user_row('{DB_AUTH_UID}'::uuid))
with
  check (can_access_user_row('{DB_AUTH_UID}'::uuid));

grant
select
,
  insert,
update,
delete on public.admindevice to authenticated;
grant usage, select on sequence public.admindevice_id_seq to authenticated;
"""

policies_publication = f"""
create policy "client_publication_select" on public.publication for
select
  to authenticated using (can_access_user_row('{DB_AUTH_UID}'::uuid));

grant
select
  on public.publication to authenticated;

create policy "client_publication_update" on public.publication
for update
  to authenticated using (can_access_user_row('{DB_AUTH_UID}'::uuid))
with
  check (can_access_user_row('{DB_AUTH_UID}'::uuid));

grant
update on table public.publication to authenticated;
"""

policies_post = f"""
create policy "client_post_select" on public.post for
select
  to authenticated using (can_access_user_row('{DB_AUTH_UID}'::uuid));

grant
select
  on public.post to authenticated;

create policy "client_post_update" on public.post
for update
  to authenticated using (can_access_user_row('{DB_AUTH_UID}'::uuid))
with
  check (can_access_user_row('{DB_AUTH_UID}'::uuid));

grant
update on table public.post to authenticated;
"""

script_list.append(policies_admindevice)
script_list.append(policies_post)
script_list.append(policies_publication)
