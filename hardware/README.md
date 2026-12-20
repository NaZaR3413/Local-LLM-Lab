# Hardware profiles

Describe each machine used in an [experiment](../experiments/README.md) so readers can tell which results are comparable. Use stable, anonymous IDs such as `machine-01` and `machine-02`.

Create one profile per hardware configuration when it is first used. A profile such as `machine-01.yaml` should include CPU model and core count, installed RAM, GPU and dedicated or shared memory, storage type and operating system.

Record changing conditions such as free RAM, power mode and runtime version with each run. If a machine gets a significant upgrade, give the new configuration a distinct profile ID and retain the old profile for historical runs.

## Registered machines

- [machine-01](machine-01.yaml) · Intel Core i5-1135G7, 8 GiB RAM, Windows 11

Omit usernames, hostnames, serial numbers, network addresses and private paths.
