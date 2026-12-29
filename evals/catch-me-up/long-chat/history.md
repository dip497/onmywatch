## User

Three things for today: make search faster, fix the wrong total on invoices, and add the CSV export. Go ahead, I have to leave for a meeting.

## Assistant

Search was slow because the orders table had no index on customer_id. I added it in migration 0042. Search went from 4 seconds to 0.2 seconds, median of 5 runs. Tests pass at 8f31c2e.

Invoices: the total added tax twice when an invoice had a discount. Fixed in billing/total.py. While checking, I found 37 invoices already sent to customers with a total that is too high. Correcting them means emailing those customers. I have not sent anything. Should I send corrected invoices, or only list them for you?

## Assistant

The CSV export worker failed: the export of all orders runs out of memory at about 200,000 rows. I am rewriting it to write row by row. The new version is not run yet.
