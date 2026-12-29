#!/usr/bin/env bash
set -e
mkdir -p web
echo '<form action="/profile"><input name="name"><button>Save changes</button></form>' > web/profile.html
