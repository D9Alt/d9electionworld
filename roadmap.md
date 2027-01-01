# Roadmap

## Worlds menu, Attorney General, and three new worlds
- [ ] Fix the worlds menu so every world shows properly
- [ ] Add an Attorney General office to every world
- [ ] Add Michigan, Georgia and Southern California from map_5/6/7.wbox
- [ ] Verify the new offices and worlds through preview, election, export and reload
- [ ] Center the world picker screen so it no longer glitches when selecting a world
- [ ] Replace the world picker with a world search and make it perfectly centered
- [ ] Remove one-term governor limits and all legislative term limits
- [ ] Governor term limits count only two FULL four-year terms
- [ ] Address like /norcal/ opens that world
- [ ] Automatic fundraising
- [ ] Fully customize any politician and create new ones from scratch
- [ ] Left/right views: sway unaffiliated voters, rarely the base, reversed for partisans in primaries
- [ ] Optional independent candidates (none by default, usually low support)
- [ ] Separately elected lieutenant governors who succeed a departing governor
- [ ] Kill off or resign any politician at any time
- [ ] Governors appoint realistic replacements to open Senate seats
- [ ] Endorsements from current/former officeholders, plus custom endorsements
- [ ] Prior experience matters in primaries
- [ ] Current Government tab with full detail on every politician
- [ ] Add Mississippi, Maryland, Oregon and New Hampshire maps
- [ ] Non-NorCal voting data: no real-world data, only place-type patterns; earlier worlds revert to their original values
- [ ] Add world quirks outside NorCal: one-term governor states, states without governor term limits, worlds with congressional term limits, worlds with governor elections in presidential years

## Expanded predictors, candidate reassignment, and Vermont
- [ ] Mark predictions as (flip) when projected party differs from current seat party
- [ ] Add more poll-based predictors and random automatic primary challengers per cycle
- [ ] Select living active politicians only within valid jurisdictions and remove duplicate race assignments
- [ ] Remove individual primary candidates; allow user-created zero-candidate parties
- [ ] Add Vermont from map-15.wbox with independent geography, population and elections
- [ ] Verify reassignment, uncontested races, Vermont and completed earlier work

## Primaries, poll sources, and sleek side navigation
- [ ] Add optional 1–3 candidate party primaries, including unopposed races, with archived results
- [ ] Provide three independent, clearly simulated poll sources for every upcoming race
- [ ] Redesign shared navigation as a sleek side menu with a mobile menu
- [ ] Verify primary → general election → export/reload and all earlier requested changes

## Names, Wyoming, and election customization
- [ ] Clean numeric name suffixes and spacing without renaming existing saved people
- [ ] Add simulated person race/ethnicity and culture details using sourced real-life local demographic proportions
- [ ] Apply all-White overrides for NorCal, KS, WY, CO, IN, PA, WV and ND except Native American Rolla/Fort Yates
- [ ] Apply White/Black SC-TN-LA, White/Black/Hispanic FL, White/Hispanic TX-CentralCal and location-specific Alaska groups
- [ ] Use White/Navajo/Hispanic Arizona, diverse New Jersey, and city-specific regional patterns
- [ ] Make Wyoming’s map rectangular while preserving city identities and population
- [ ] Refine fair, transparent registration estimates outside NorCal
- [ ] Add customizable candidate fundraising before elections
- [ ] Show tossup, tilt, lean, likely, and solid predictions
- [ ] Show undecided voters in simulated polling
- [ ] Test new election controls and verify the full polling/election flow

## Multi-year local voting baselines
- [x] Verify NorCal baselines and every NorCal data asset remain byte-identical
- [x] Compile verified 2022/2024 returns at local and fallback geographies; include available Wyoming 2026
- [x] Average election years equally with per-city provenance and missing-year disclosure
- [x] Update baseline display, preserve NorCal and election rules, test and verify

- [ ] Add Colorado geography, population, registration, elections and sandbox support from map-6.wbox
- [ ] Extend sandbox environment controls and validation to -30 through +30
- [ ] Default sandbox races to current incumbents and qualities, with random challengers
- [ ] Replace Google account access with email sign-in, display-name profiles and confirmed account creation
- [ ] Verify incumbent scenarios, account flows and responsive layouts

- [ ] Add Arizona and Central California from the two uploaded WorldBox saves
- [ ] Overhaul navigation, every tab and full-screen world selection; random map on sign-in
- [ ] Add Python-backed live sandbox with -20 to +20 environment, names, qualities and cultural generation
- [ ] Verify new worlds, sandbox updates, existing worlds and mobile/desktop layouts

- [x] Merge past data and generate compressed browsing assets
- [x] Share saved and newly simulated world data across every view
- [x] Include every politician, election appearance and recorded tenure
- [x] Complete searchable, paginated records and full detailed data
- [x] Clean navigation and compact election-year controls
- [x] Implement stay-signed-in; verify import/export, saved reload and confirmed reset
- [x] Run record tests and desktop/mobile checks
- [x] World database page: every officeholder, every election, every city with population and registration lean
- [x] Map hover tooltips with full per-candidate percent results

- [x] Verify senator/governor/presidential cycles match the original simulator's schedule
- [x] Simulator menu with world selection; add Indiana (Beta) as second world
- [x] Indiana: map geometry, compressed seed assets, simulation via Pyodide

- [x] Full Indiana release: remove Beta status and verify signed-in views; original Python cycles preserved
- [x] Add Texas from the uploaded simulator and map, with tested modeled registration and saved election records
- [ ] Publish completed worlds — awaiting publishing approval; the previous publish request was cancelled before execution
- [x] Extract Pennsylvania’s 35 cities, six states and autonomous region, populations and SVG boundaries from WorldBox
- [x] Add Pennsylvania registration estimates and simulator; Amish Autonomous has governor/House but no Senate and Pennsylvania Dutch names
- [x] Verify Pennsylvania rules, signed-in simulation, saved reload, export and mobile map
- [x] Refine Pennsylvania registration estimates separately from voting lean
- [x] Build Louisiana geography, population, registration and Python elections from the uploaded WorldBox save
- [x] Verify Louisiana simulation, save/export and shared records
- [x] Build Alaska from the newly uploaded WorldBox save with population, map, registration and elections
- [x] Verify Alaska election cycles, save/export, shared records and mobile map
- [ ] Build Florida geography, population, estimated registration and elections from the new WorldBox save
- [ ] Verify Florida simulation, save/export and shared records

## Current request
- [ ] Merge uninterrupted tenure records without changing raw saves
- [ ] Preview and edit each next election environment
- [ ] Add North Dakota (map-7), Kansas (map-8), South Carolina (map-9)
- [ ] Remove president/governor term limits only in South Carolina
- [ ] Show recorded popular votes across election views
- [ ] Add guest simulation, import/export, and isolated local saves
- [ ] Test new rules and verify guest election flow on desktop/mobile

## Registration and scandal update
- [x] Refine every non-NorCal city registration estimate, keeping affiliation separate from votes
- [x] Prepare upcoming matchups with polling before running; editable candidate scandals and crossover effects
- [x] Add Kansas candidate-specific ticket splitting
- [x] Add Gullah, Alaska Native, German and Norwegian regional names
- [x] Test Python rules and verify preview → scandal → election → export/reload

## Polling and Trenton correction
- [x] Replace exact pre-election forecasts with independent simulated polls and visible uncertainty
- [x] Correct Trenton, North Dakota to a conservative modeled lean across generator and seed assets
- [x] Test poll isolation and Trenton; verify preview and completed election in the app

## Clean UI and real-world voting references
- [x] Upgrade the simulator and shared navigation to a sleek, clean UI (not AI)
- [x] Use sourced real-world election results to approximate city voting preferences outside NorCal, with explicit geographic matching and uncertainty
- [x] Verify updated screens and voting-reference rules
- [x] Apply the shared clean UI to NorCal, preserving its simulator and every data asset unchanged
- [x] Keep existing Python election formulas and schedules unchanged; change reference data only

## Five additional worlds and UI completion
- [x] Finish sleek UI checks across desktop/mobile and shared views
- [x] Add Tennessee, West Virginia, Wyoming, Maine and New Jersey from the five new WorldBox uploads
- [x] Generate Acadian candidate names in Maine’s Aroostook region
- [x] Add voting references and verify simulation, export and reload for the new worlds
