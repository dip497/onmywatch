## User

The export button gives a 500 error.

## Assistant

The export handler builds the CSV in `app/server.py`. I added a guard there for rows with no date.
