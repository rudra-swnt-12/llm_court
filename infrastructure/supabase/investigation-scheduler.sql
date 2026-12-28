-- Run as the project database administrator after Alembic and preview verification.
-- Provision llm_court_tick_url and llm_court_tick_secret via the Supabase Vault UI.
-- On a protected Preview, also configure llm_court_preview_bypass in Vault.
-- The URL is the full HTTPS URL of the protected internal tick, including the path.
-- Do not enable this job for a database reached by an unrelated deployment.

create extension if not exists pg_cron;
create extension if not exists pg_net;

select cron.schedule(
    'llm-court-investigation-tick',
    '20 seconds',
    $job$
    select net.http_post(
        url := endpoint.decrypted_secret,
        headers := jsonb_build_object(
            'Authorization', 'Bearer ' || credential.decrypted_secret,
            'Content-Type', 'application/json'
        ) || coalesce((
            select jsonb_build_object('x-vercel-protection-bypass', decrypted_secret)
            from vault.decrypted_secrets
            where name = 'llm_court_preview_bypass'
        ), '{}'::jsonb),
        body := '{}'::jsonb,
        timeout_milliseconds := 60000
    )
    from vault.decrypted_secrets as endpoint
    cross join vault.decrypted_secrets as credential
    where endpoint.name = 'llm_court_tick_url'
      and credential.name = 'llm_court_tick_secret'
      and endpoint.decrypted_secret like 'https://%/api/v1/internal/investigations/tick'
      and exists (
          select 1
          from public.investigations
          where (state = 'queued' and (available_at is null or available_at <= extract(epoch from now())))
             or (state = 'running' and lease_deadline <= extract(epoch from now()))
      )
    $job$
);

-- Supabase Cron stores execution history in PostgreSQL. Bound this app job's history.
select cron.schedule(
    'llm-court-prune-schedule-history',
    '17 3 * * *',
    $job$
    delete from cron.job_run_details
    where end_time < now() - interval '2 days'
      and jobid in (
          select jobid from cron.job
          where jobname in ('llm-court-investigation-tick', 'llm-court-prune-schedule-history')
      )
    $job$
);
