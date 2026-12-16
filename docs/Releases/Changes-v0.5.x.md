# Changelog

## v0.5.91

- Dependencies: `aiohttp` 3.11.11 -> 3.14.4 and `cbor2` 5.6.5 -> 5.9.0, for 15 HIGH CVEs reported by Trivy in the detectors image. No API change; `/health` falls back to the socket address when a request has no `Host` header. PR #544.

## v0.5.90

- EVM transaction model: records from trunk3 0.18, 0.20 and 0.21 parse the same way. trunk3 0.21 writes every optional field as `null` instead of leaving the key out; `block.total_difficulty: null` used to raise and stop the transactions consumer.
- Fields the trunk declares optional now accept a missing key or `null`: block `total_difficulty`, `nonce`, `sha3_uncles`; tx `gas_price`, `root` (`receipt_root`), `status` (`receipt_status`). Same change on `chains/evm` `EVMBlock` / `EVMTransaction`.
- `gas_price` and `status` can now be `None`: comparisons such as `status == 1` keep working, arithmetic on `gas_price` should check for `None`. PR #545.

## v0.5.89

- Add `sentinel.utils.condition`: the Extractor's Condition syntax (comparisons, `%`, `++` / `--`, once, new max / min) parsed in one place, with `Threshold` for a series of values.
- Add `sentinel.utils.error_tracking`: `ErrorTrackingSchema` (Track Errors, Track Errors (always)) and `ErrorTracker`, one alert per error until it clears, or every time with always.
- Add `sentinel.utils.cron`: `CronSchema` and `cron_interval_ms`, the `cron` field read as a time window (a duration, milliseconds, a 5-field cron or a Quartz expression). PR #542.

## v0.5.88

- Kafka transactions channel: the empty-block placeholder record the trunk publishes (empty `hash`, `block.transaction_count == 0`, no `gas_price`/receipt fields) is skipped with a debug log instead of raising, so a sentry on a chain with empty blocks (ADI) no longer restarts on it; any other validation error still raises (#540)

## v0.5.87

- Canton: `CantonUpdate.participant_id` (optional), the node the trunk read the update from, taken by `from_json_api` and `snapshot_from_json_api`; the sentry base reads a `participant_id` parameter (profile or monitoring condition), drops other nodes' updates and snapshots before deduplication, deduplicates by `(participant_id, update_id)`, still accepts records without the field, and `emit` adds `source_participant_hash` (#538)

## v0.5.86

- Add ADI Network: `adi` in the blockchain definitions (chain id 36900, currency ADI) and `NetworkTag.ADI`, so a detector can run with `network: adi` (#534)

## v0.5.85

- Add `sentinel.utils.message.render_message`: fills the `{name}` placeholders of a message template from a dict, leaves unknown placeholders as written, falls back to a default for a blank template, and fills each value once (#535)

## v0.5.84

- Canton sentry base: `init` configures from the profile before applying the condition in force, so a detector's own `init` must not configure again; `emit` flattens metadata to a map of strings, with the description under `desc` and the update id under `tx_hash`, which is what the platform's event service reads (#532)

## v0.5.83

- Canton sentry base: monitoring conditions arrive the platform's way, the `config` channel's raw record through a `RemoteMonitoringConditionsDB` ingested at init; the newest active condition of the detector is applied on top of the profile, its party becomes a monitored party, and every alert carries its id as `cid` (#530)

## v0.5.82

- Canton event model: a `CantonEvent` keeps every ledger fact of the event (`created_at`, `acs_delta`, `interface_ids`), and the contract data (`contract_key`, `interface_views`, `exercise_result`) with `keep_payload`, like the payload (#528)
- Canton sentry base: a monitoring condition reaches a detector only when its schema name is that detector's policy name (#527)

## v0.5.81

- Do not let a single record stop the monitoring conditions ingest: the `source` is read off the raw record before parsing, the parse is guarded, and the rebuild loop carries on per record (#522)
- Fix `Configuration.config` default factory — `typing.Dict` is not callable, so every record without a `config` field raised `TypeError` (#522)

## v0.5.80

- Canton sentry base: `metadata.policy` (manifest name, version, monitoring condition id) on every event, and deduplication of republished updates by `update_id` (#524)

## v0.5.79

- Add the Canton participant update model (`sentinel.models.chains.canton`), the `updates` Kafka and file channels, and the `CantonUpdateDetector` sentry base with hashed ids, a common `emit`, and a monitoring-condition hook (#521)
- Add `OutboundWebhookChannel` for delivering events to a client's own receiver (#521)
- Add `CANTON` to the manifest network tags (#521)

## v0.5.78

- Add cleanup logic for empty monitored contracts managed as entities (#518)

## v0.5.77

- Add FIREWALL to manifest tag (#514)

## v0.5.76

- Add polygon amoy and ethereum holesky in definitions (#512)

## v0.5.75

- Add zeta network in definitions (#510)

## v0.5.74

- Set default value for `chain_uid` in Contract model (#508)

## v0.5.73

- Rename `sepolia` to `ethereum_sepolia` in the blockchain definitions (#504)

## v0.5.72

- Make the `chain_uid` field optional (#503)

## v0.5.71

- Make the `address` field optional (#501)

## v0.5.70

Fix

- Make the `implementation` field optional (#499)

## v0.5.69

Refactoring

- Remove `proxy_address` and add a new `implementation` field (#497)
- Update the current `address` logic to ensure it is always populated (#497)

## v0.5.68

Feature

- add hash calculated event id

Test

- remove sqlite version tests

## v0.5.67

Feature

- Update deps (#492)
- Add new sqlite version support (#491)

Fix

- Prevent out of list error in extracting data from topics (#493)

## v0.5.66

Feature

- Add sepolia network in definitions (#489)

## v0.5.65

Fix

- Typos in bytecode hash types (#487)

## v0.5.64

Feature

- Add options to select hash type for bytecode hash calculation (#485)

## v0.5.63

Fix

- Handling async web3 connection due to changes in web3 lib

## v0.5.62

Feature

- Add field validator for block field: total difficulty
- Add verification utils for models

Fix

- Transaction format handling (#481)

Test

- Add test model resources
- Add tests for transaction model
- Add tests for model utils

## v0.5.61

Feature

- Upgrade deps versions (#479)

Refactoring

- Code refactoring for standard abi signatures

## v0.5.60

Feature

- Upgrade aiohttp version to 3.10.11 (#477)
- Add ignore macos specific files
- Add descriptions for utils/address + add tests

Test

- Add tests for leading zero address handling (#476)

Fix

- Normalize_address function to preserve significant leading zeros in Ethereum addresses (#475)


## v0.5.59

Fix

- Fix none proxy address in monitoring config (#473)

Refactoring

- Code refactoring for remote monitoring conditions (#472)

## v0.5.58

Feature

- Make block.total_difficulty field optional in transaction model (#470)

## v0.5.57

Fix

- fix: ignore empty messages when consuming kafka records (#468)

## v0.5.56

Feature

- Support multi format detector schema versions (#465)
- Handling exact and main versions + error handling
- Error handling for incorrect main schema version and detector config version

Fix

- Error handling for corrupted data (#466)

Test

- Fix versioning in monitoring conditions db

## v0.5.55

Feature

- Support manifests with bug versions in one detector (#463)
- Add bugfix version check util
- Monitoring config support bugfix version(-s) for processing)
- Update UI schema automatically with last severity field (#461)
- Update manifest for monitored address tx monitor
- Use severity field in ui order as default behavior
- Add title and icon fields for manifest (#459)
- Update gitbook summary script and summary.md (#457)
- Add manifest fields: title and icon (#450)
- Handling delete events in monitoring configs (#448)
- Handling active/inactive config changes in monitoring config
- Use contact for detector source name
- Update balance monitor manifest for supporting us schema
- Update manifest to support ui schema field
- Add flat transaction models and documentaion (#447)
- Add handling proxy address for monitore contract (#441)
- Add UI schema for manifest (#439)
- Handling non author values in manifest (#434)
- Add ui schema annotations (#432)
- Move author field to metadata model and fix ui schema field name (#431)
- Log exception insufficient data bytes in filter events (#429)
- Change logging order for label db (#428)
- Add vechain transaction input (#421)
- Add vechain definitions
- Add transaction models for different chains
- Add basic test for vechain transaction
- Extend vechain transaction model and tests
- Add vechain transaction detector
- Add inbound vechain transaction channel
- Reorg static abi structure (#416)
- Add transparent proxy abi signatures (#412)
- Monitoring configs command (#411)
- Add abi signature search by hash and name
- Add config dn instead of target db
- Add config command instead of target command
- Add tests for monitoring configs
- Add remote monitoring config db
- Add connection error handling for http event
- Reorg static abi structure
- Remove duplicates
- Search abi signature by hash (#414)
- Sending adhoc events (#406)
- Add abi signature search by hash and name
- Add pytest-httx to dev requirements
- Add http event service
- Add tests for http events service
- Update dependencies
- Add manifest tag as string type (#404)
- Add financial tag for manifest (#402)
- Generate summary file in docs (#401)
- Apply gitbook structure and configuration (#395)
- Add tags and network tags (#393)
- Manifest get parameters handling (#391)
- Upgrade versions in pyproject and dev requirements (#374)
- Add status for failed manifest registration (#387)
- Add normalize address util and tests (#372)
- Add default value for receipt effective gas price (#370)
- Add shorten ethereum address (#368)
- Update sentry diagrams
- Update comments for remote monitoring conditions
- Add tags and network tags for detector manifest
- Add comments for monitoring condition database methods
- Add return type for method all() in local dex db

Test

- Add tests for manifest api to update ui schema (#462)
- Add py 3.12 and 3.13 for tests (#456)
- Support several sqlite versions (#455)
- Add abi event withdrawal filtering (#418)
- Update tests for handling transfer event with empty data
- Comment test filter events withdrawal
- Add tests for monitoring configs

Fix

- Add new sqlite version support (#458)
- Last time handling in monitoring conditions (#454)
- Handle null title field in manifest (#452)
- Handling null proxy address in monitoring contract db (#445)
- Handling empty addresses in monitoting address db (#443)
- Pass author value during manifest creation (#436)
- Handling empty data value in extract_data_from_event_log
- Add missed args for local monitored contract db (#426)
- Add from_settings method for local monitored contract db (#424)
- Versions in change log
- Remove skip 0x data block for event filter
- Versions in change log
- Add missed network tags during manifest registration (#408)
- Error handling during manifest registration (#389)

Refacroting

- Cosmetic changes in remote label db (#438)
- Add comments for evm transaction models
- Remove unused files
- Commit transaction logging
- Handling last time for monitoring conditions
- Change order of filtering monitoring configs

Documentation

- Update links to release notes (#398)
- SDK overview update (#396)
- Update data model details per databases (#386)
- Update trace details (#385)
- Update monitoring contract db (#384)
- Update monitoring contract details
- Update monitoring conditions db (#383)
- Update monitoring conditions database
- Update mixer database (#382)
- Update label database (#381)
- Update dex db (#380)
- Update dex address details
- Update contract db (#379)
- Update blacklist db details (#378)
- Update suspicious account db methods (#377)
- Fix refs to databases (#376)
- Add details about address db (#375)

## v0.5.54

Feature

- Add title and icon fields for manifest (#459)
- Update gitbook summary script and summary.md (#457)

Fix

- Last time handling in monitoring conditions (#454)

Test

- add py 3.12 and 3.13 for tests (#456)
- support several sqlite versions (#455)

## v0.5.53

Fix

- Handle null title field in manifest

## v0.5.52

Feature

- Add manifest fields: title and icon (#450)
- Changes in GitHub CI/CD workflows

## v0.5.51

Feature

- Handling inactive monitoring configs (#448)
- Add flat transaction models and documentaion (#447)

## v0.5.50

Fix

- Handling null proxy address in monitoring contract db (#445)

## v0.5.49

Fix

- Handling empty addresses in monitoting address db (#443)

## v0.5.48

Feature

- Add handling proxy address for monitore contract (#441)

## v0.5.47

Feature

- Add UI schema for manifest (#439)
- Update balance monitor manifest for supporting us schema (examples/)

## v0.5.46

Feature

- Pass author value during manifest creation (#436)

## v0.5.45

Feature

- Handling non author values in manifest (#434)

## v0.5.44

Feature

- Add ui schema annotations (#432)
- Move author field to metadata model and fix ui schema field name (#431)

## v0.5.43

Feature

- Change logging order for label db (#428)

Fix

- Log exception insufficient data bytes in filter events (#429)


## v0.5.42

Fix

- Add missed args for local monitored contract db (#426)

## v0.5.41

Fix

- Add from_settings method for local monitored contract db (#424)

## v0.5.40

Feature

- Add VeChain transaction input (#421)
- Add VeChain definitions
- Add VeVhain transaction model and tests

## v0.5.39

Testing 

- Add abi event withdrawal filtering (#418)

## v0.5.38

Feature

- Reorg static abi structure (#416)
- Search abi signature by hash (#415)

## v0.5.37

Feature

- Add transparent proxy abi signatures (#412)
- Add connection error handling for http event

## v0.5.36

Fix

- Add missed network tags during manifest registration (#408)

## v0.5.35

Feature

- add pytest-httx to dev requirements
- add http event service and tests
- add tests for http events service
- update dependencies

## v0.5.34

Feature

- Add manifest tag as string type (#404)

## v0.5.33

Feature

- Add financial tag for manifest (#402)
- Generate summary file in docs (#401)

Documentation

- update links to release notes (#400)
- SDK overview update (#396)
- apply gitbook structure and configuration (#395)

## v0.5.32

Feature

- Add tags and network tags for detector manifest

Documentation

- update sentry diagrams

## v0.5.31

Feature

- Manifest get parameters handling

## v0.5.30

Fix

- Error handling for manifest registration

## v0.5.29

Feature

- Add status for failed manifest registration (#387)
- Upgrade versions in pyproject and dev requirements (#374)

Documentation

- Update database details

## v0.5.28

Feature

- Add normalize address util and tests (#372)

## v0.5.27

Feature

- Add default value for receipt effective gas price (#370)

## v0.5.26

Feature

- add shorten ethereum address (#368)

## v0.5.25 (Cumulative release)

Feature

- Add license
- Use requirements files for deployment and dev profiles
- Improve performance of removing outdated blocks (#347)
- Handle missed env vars required for manifest api (#346)
- Use token from env vars instead of generating new ones every time (#344)
- Add transaction log entries filter by ABI signatures (#343)
- Make tx_type and receipt_effective_gas_price fields optional (#341)
- Add telos chain to definition (#339)
- Add concurrency protection for publish and release Github workflows (#338)
- Core sentinel database (#336)
- Add monitoring target command
- Load env vars from SENTINEL_ENV_PROFILE
- Add new logic for handling manifest severity (#330)
- Use numeric severity for manifest (#329)
- Handling manifest status (#326)
- Connection error handling for manifest api (#325)
- Add filtering manifests by status
- increase deps and dev/deployment tools versions
- Add monitored target model (#316)
- Get address conditions return config only (#314)
- Add cid field for event message (#310)

Documentation

- Add data models (#362)
- Re-org documentation structure
- Add templates for detectors (#361)
- Add Obsidian support
- Update documentation for processes, transaction and block detectors (#354)
- Update channel details (#353)
- Update commands details (#352)
- Update bundle description
- Update sentry documentation (#348)

Fix

- Empty topics list issue
- double status in manifest api (#328)
- Fix manifest schema for tags field(#323)
- Increase kafka connection timeout for monitoring  conditions db (#317)
- Remove duplicates in monitoring conditions (#312)

## v0.5.24

Feature

- Add license
- Use requirements files for deployment and dev profiles

Documentation

- Add data models (#362)
- Re-org documentation structure
- Add templates for detectors (#361)
- Add Obsidian support
- Update documentation for processes, transaction and block detectors (#354)
- Update channel details (#353)
- Update commands details (#352)
- Update bundle description

## v0.5.23

Feature

- Improve performance of removing outdated blocks (#347)
- Handle missed env vars required for manifest api (#346)

Docs

- Update sentry documentation (#348)

## v0.5.22

Feature

- Use token from env vars instead of generating new ones every time (#344)
- Add transaction log entries filter by ABI signatures (#343)

## v0.5.21

Feature

- Make tx_type and receipt_effective_gas_price fields optional (#341)

## v0.5.20

Feature

- Add telos chain to definition (#339)
- Add concurrency protection for publish and release Github workflows (#338)

## v0.5.19

Feature

- Core sentinel database (#336)
- Add monitoring target command
- Load env vars from SENTINEL_ENV_PROFILE

Fix

- Empty topics list issue

## v0.5.18

Feature

- Add new logic for handling manifest severity (#330)
- Use numeric severity for manifest (#329)

Fix

- double status in manifest api (#328)

## v0.5.17

Feature

- Handling manifest status (#326)
- Connection error handling for manifest api (#325)

## v0.5.16

Feature

- Add filtering manifests by status

Fix

- Fix manifest schema for tags field(#323)

## v0.5.15

Feature

- increase deps and dev/deployment tools versions

## v0.5.14

Merge conflict release

## v0.5.13

Feature

- Add monitored target model (#316)

Fix

- Increase kafka connection timeout for monitoring  conditions db (#317)

## v0.5.12

Feature

- Get address conditions return config only (#314)

## v0.5.11

Fix

- Remove duplicates in monitoring conditions (#312)

## v0.5.10

Feature

- Add cid field for event message (#310)

## v0.5.9

Fix

- Missed kwargs in remote trace db constructor (#308)

## v0.5.8

Fix

- from settings method for remote trace db (#306)
- from settings method for contract and standard abi signatures db (#305)

## v0.5.7

Fix

- time to run handler in dispatcher (#303)

## v0.5.6

Fix

- from settings method for local address db (#301)

## v0.5.5

Fix

- Pass sentry name and hash parameters to db (#299)
- Update interval for remote monitored contract db (#298)
- Default value for metadata field in events channel (#297)

## v0.5.4

Fix

- Add from_setting method for address dbs (#295)
- Add from_setting method for label and mixer dbs (#294)

## v0.5.3

Fix

- Add from_setting method for inbound/outbound tx channel
- Parameters in remote monitored contract

## v0.5.2

Feature

- Add from_settings method for monitored contract db (#290)

## v0.5.1

Feature

- Monitoring conditions helpers (#288)
- Integrate monitoring conditions with channel (#287)
- Detector configuration from kafka topic (#285)
- Add manifest command for managing sentry schema and metadata

## v0.5.0

Feature

- Group metrics by type and name in formatter (#282)
- Publish dispatcher metrics (#281)
- Add utils for publishing metrics
- Use async publish metrics in outbound metrics channel
- Activate sentries status metrics for dispatcher
- Dispatcher processing status
- Local monitoring env (#280)
- Improve metrics server logging (#278)
- Add connection error handling to metric server
- Implement http interface for outbound metric channel (#276)
- Run web servers (metrics) as async task
- Activate metrics for example tx detector (#272)
- Update tx detector profile to new configuration
- Add from_settings method for inbound kafka transactions channel
- Metrics registry in outbound metrics channel (#269)
- Migrate tx and block detectors to core v2 (#268)
- Upgrade deps versions (#267)
- Integrate telemery with sentry process (#266)
- Add metrics server as sentry
- Add metrics handler
- Inbound and outbound metrics channel (#265)
- Common handler logic for async core sentry (#264)
- Add from_settings and stop_after features for channels
- Sentinel Core v2 features 

Fix

- Prometheus metrics formatter (#279)
- Handling metrics and publishing in prometheus format

Refactoring

- Remove outdated code
- Issue with healtheck and metrics (#273)
- Re-use logger and metrics queue
- Remove prev version of dispatcher
- Remove outdated parameters
- Deprecate load_project_settings()
- Code optimization for core v2 channels
