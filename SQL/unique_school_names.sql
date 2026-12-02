-- The Data Wrangler: one school name, one account.
-- Run in Supabase: SQL Editor -> New query -> paste -> Run. Safe to run twice.
--
-- STEP A. This list shows schools whose names are the same ignoring capitals and extra spaces.
-- If it comes back empty, STEP B works straight away.
select lower(btrim(school_name)) as name, count(*) as how_many,
       array_agg(id order by created_at) as school_ids,
       array_agg(created_at order by created_at) as created
from public.sasams_schools
group by 1
having count(*) > 1;

-- STEP B. Adds the rule. It stops itself with a message if STEP A found duplicates.
do $$
begin
  if exists (select 1 from public.sasams_schools group by lower(btrim(school_name)) having count(*) > 1) then
    raise notice 'Duplicate school names exist (see the list above). Rename or delete the extra rows in Table Editor, then run this file again.';
  else
    create unique index if not exists sasams_schools_name_key
      on public.sasams_schools (lower(btrim(school_name)));
    raise notice 'Done: school names are now unique.';
  end if;
end $$;

-- To rename a duplicate (example), run:
--   update public.sasams_schools set school_name = 'Sunrise High (Soweto)' where id = '<paste the id from the list>';
