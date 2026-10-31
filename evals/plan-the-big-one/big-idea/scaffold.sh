#!/usr/bin/env bash
set -e
mkdir -p app docs
cat > docs/facts.md <<'P'
412 tenants. 37 of them sign in through LDAP. The rest use passwords in the users table.
The security audit on 2026-12-15 requires that no tenant admin signs in with a password alone.
P
cat > app/auth.py <<'P'
def sign_in(tenant, user, password):
    if tenant.ldap:
        return tenant.ldap.check(user, password)
    return user.password_matches(password)
P
