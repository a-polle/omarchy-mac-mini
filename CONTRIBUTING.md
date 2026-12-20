# Reporting another Mac mini

Include the model identifier, CPU, RAM, graphics driver, Omarchy version, kernel, boot method and whether the display is local or remote. Describe what you tried, what changed and which recovery step worked. Give the exact benchmark command and repeated timings where available.

Review output before sharing. Remove usernames, serial numbers, network identifiers, personal paths and window titles. Avoid full system logs and core dumps. A report of a failed attempt is useful too.

Run `python3 -m unittest discover tests` and regenerate reports with `python3 benchmarks/publish.py`. Keep individual measurements alongside summaries. Explain any difference in test methods before comparing machines.
