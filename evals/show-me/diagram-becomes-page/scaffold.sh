#!/usr/bin/env bash
set -e
mkdir -p docs
cat > docs/services.md <<'P'
The web app calls the gateway. The gateway calls auth and orders. Orders writes to the orders database and publishes to the queue.
The billing service reads the queue and calls the payment provider. The mailer reads the queue and sends email. If payment fails, billing calls orders to cancel.
P
