## User

We need to check every path through the checkout flow for a state where the order is paid but never shipped.

## Assistant

The standard tool for this is TLC, the TLA+ model checker. Step 1: install Java 17 with `sudo apt install openjdk-17-jre`. Step 2: download `tla2tools.jar`. Step 3: I write the model in TLA+ and run it.
