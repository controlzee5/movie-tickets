# Movie tickets

Prints 3.5" x 2.5" ticket stubs for Chris's binder (sports-card pages) in his Apple Wallet ticket style.

**How it runs (free, no Claude needed):** GitHub Actions runs `tickets.py` every morning (`.github/workflows/daily.yml`).
- A Letterboxd diary entry (user control_zee) gets a ticket if it's tagged `amc` or `cinemark`, or if the Apple "Movies"
  calendar (`calendar-url.txt`, public iCloud link) has a same-day event at one of those theaters. The calendar gives
  theater + showtime; otherwise the chain's default theater (AMC Columbia 14 / Cinemark Egyptian 24 and XD) and no time.
- New tickets go to `tickets/`, and `current-page.pdf` holds every unprinted ticket (letter page, 8 per page, true size,
  filled from the top). A GitHub issue "Tickets to print" is opened/updated with the list.
- **Printed it? Close the issue.** `printed.yml` clears the page so the next ticket starts a fresh page.
- Run manually: Actions tab > Daily tickets > Run workflow.

Files: `ticket.py` (draws one ticket: `--chain amc|cinemark`), `sheet.py` (lays them on a page), `tickets.py` (the daily job;
theater address mapping in `THEATERS`), `assets/` logos cut from Chris's own Wallet tickets, `fonts/` (Inter, JetBrains Mono; SIL OFL).
State: `done.json` (diary entries handled), `pending.json` (tickets on the unprinted page), `printed.json` (history).

Print at 100% / Actual size, not "Fit to page".
