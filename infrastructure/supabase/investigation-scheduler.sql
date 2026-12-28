-- Execute with the project database administrator after Alembic.
-- Store llm_court_tick_url and llm_court_tick_secret in Supabase Vault.
-- A protected Preview also uses llm_court_preview_bypass.
-- The HTTP extension does not persist the request headers in a queue.

create extension if not exists pg_cron;
create extension if not exists http with schema extensions;

select cron.schedule(
    'llm-court-investigation-tick',
    '20 seconds',
    $job$
    do $tick$
    declare
        endpoint text;
        credential text;
        bypass text;
        headers extensions.http_header[];
        result_status integer;
    begin
        if not exists (
            select 1 from public.investigations
            where (state = 'queued' and (available_at is null or available_at <= extract(epoch from now())))
               or (state = 'running' and lease_deadline <= extract(epoch from now()))
        ) then
            return;
        end if;
        select decrypted_secret into strict endpoint
            from vault.decrypted_secrets where name = 'llm_court_tick_url';
        select decrypted_secret into strict credential
            from vault.decrypted_secrets where name = 'llm_court_tick_secret';
        select decrypted_secret into bypass
            from vault.decrypted_secrets where name = 'llm_court_preview_bypass';

        if endpoint not like 'https://%/api/v1/internal/investigations/tick' then
            raise exception 'Invalid LLM Court scheduler endpoint.';
        end if;
        headers := array[extensions.http_header('Authorization', 'Bearer ' || credential)];
        if bypass is not null then
            headers := array_append(headers, extensions.http_header('x-vercel-protection-bypass', bypass));
        end if;

        perform extensions.http_set_curlopt('CURLOPT_CONNECTTIMEOUT_MS', '5000');
        perform extensions.http_set_curlopt('CURLOPT_TIMEOUT_MS', '45000');
        select status into result_status
        from extensions.http(('POST', endpoint, headers, 'application/json', '{}')::extensions.http_request);
        if result_status is distinct from 200 then
            raise exception 'LLM Court scheduler returned HTTP %.', result_status;
        end if;
    end
    $tick$;
    $job$
);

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
