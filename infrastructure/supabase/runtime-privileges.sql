-- Run with the migration identity after creating an unprivileged llm_court_runtime login.
-- Apply only to LLM Court tables. Do not grant access to auth, vault, cron or net.
do $privileges$
declare
    table_name text;
begin
    foreach table_name in array array[
        'cases', 'investigations', 'investigation_events', 'investigation_trials',
        'trial_revisions', 'trial_observations', 'calibration_observations',
        'trial_checkpoints', 'trial_node_checkpoints', 'trial_filings', 'precedent_exclusions',
        'inference_budgets', 'inference_attempts', 'inference_cache',
        'court_accounts', 'court_account_sessions', 'court_provider_settings', 'court_provider_checks',
        'court_publications', 'court_community_entries', 'court_jury_rounds', 'court_moderation_reports',
        'live_trial_grants', 'live_trial_slots', 'court_auth_minutes'
    ]
    loop
        execute format('alter table public.%I enable row level security', table_name);
        execute format('revoke all on table public.%I from public, anon, authenticated', table_name);
        execute format('grant select, insert, update, delete on table public.%I to llm_court_runtime', table_name);
        if not exists (
            select 1 from pg_policies
            where schemaname = 'public' and tablename = table_name and policyname = 'court_server_runtime'
        ) then
            execute format('create policy court_server_runtime on public.%I for all to llm_court_runtime using (true) with check (true)', table_name);
        end if;
    end loop;
end
$privileges$;

grant usage on schema public, extensions to llm_court_runtime;
grant select on table public.alembic_version to llm_court_runtime;
grant usage, select on sequence public.cases_id_seq to llm_court_runtime;
