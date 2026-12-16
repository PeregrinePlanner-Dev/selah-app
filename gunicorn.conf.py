# Gunicorn settings. Gunicorn loads this file automatically from the folder it
# starts in, whatever start command Render uses.
#
# Added 2026-12-16. Render's start command is plain `gunicorn app:app`, and
# Render ignores the Procfile, so the Procfile's `--workers 2 --timeout 90`
# never took effect: production ran 1 worker with gunicorn's default 30s
# timeout. Any answer over 30s was killed mid-reply ("Something went wrong",
# Sentry PYTHON-8/9/G). Change these values HERE, not in the Procfile.

# Must match WORKER_TIMEOUT_SECONDS in engine.py.
timeout = 90

# Two, so one long answer does not hold up everyone else on the site.
workers = 2

# Each worker's memory grows by about 3 MB per chat (seen on Render,
# 2026-12-16) and the plan has 512 MB, so restart each worker now and then.
# A worker finishes the request it is on before it restarts.
max_requests = 100
max_requests_jitter = 20
