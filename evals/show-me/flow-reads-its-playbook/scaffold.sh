#!/usr/bin/env bash
set -e
mkdir -p docs
cat > docs/reset.md <<'P'
Password reset: the person enters an email on the Forgot password screen and always sees Check your email.
The link opens the New password screen. An expired link shows Link expired, with a button back to Forgot password. A saved password goes to Home.
P
