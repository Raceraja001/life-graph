"""The daily morning report: a short, plain-English account of the last 24 hours.

At ``morning_report_time`` owner-local (the automation timezone, else
``user_timezone``; default 06:30) the worker (workers/morning_report.py)
builds one per tenant: night-shift merged / waiting / failed / dismissed
counts, breakers tripped, the scheduled health check's result, prod releases
(``prod-*`` tags), sandbox image health, external check results (external.py:
race-app's nightly smoke and visual check), and what truly needs the owner (a due
keep-or-not sample, real failures). It is stored (``job_runs``, job
``morning_report``), served at ``GET /kernel/reports/morning`` and sent as an
automation notice: notification, Web Push and Telegram once a chat is paired.
No model call.
"""
