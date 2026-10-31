#!/usr/bin/env bash
set -e
mkdir -p docs
cat > docs/seats.md <<'P'
Booking a seat has two steps. First the server reads the seat row and checks that it is free. Then it writes the booking.
The two steps are separate database calls with no lock and no unique index. Many people can book at the same time.
P
