# Expedition Vehicles 1.1.0

Three new vehicles for exploring and hauling, built from the **Vehicles** tab in their own **Expedition Vehicles** section:

- **Expedition Rover**: a two-seat, open-frame explorer with roll cage, roof lamp bar and spare wheel. A little faster (top speed 24) and grippier than the standard rover. Its own petrol engine sound. 39 storage slots. Costs the same as the rover.
- **Cargo Truck**: a heavy cab-forward truck with a big cargo box and **120 storage slots**, three times a rover. Slow (top speed 16) and steady, with a deep diesel engine sound and a turbo whistle when you push it. Costs 1.5x a rover.
- **Hover Bike**: a fast, light twin-nacelle bike (top speed 32) for a rider and a passenger. It **glides over calm water** instead of sinking. Turbine sound. 15 storage slots. Costs 1.25x a rover.

All three:
- have headlights and tail lights that come on at night;
- charge in the Vehicle Hangar like the standard rover;
- have two seats (driver and passenger) and wheels that spin and steer;
- show a **speed readout** (km/h) at the bottom right while you drive. This works in the standard vehicles too.

## New in 1.1.0
- You now sit properly **in** the seats of all three vehicles. The Cargo Truck got a roomier cab with a lower floor, so you sit under the roof with a clear view out of the windscreen.
- The speed readout uses a new sharp on-screen font.

## Requirements
- EdenMods with **Eden Mod Loader 0.9.6 or newer**. The handling, seats and engine sounds use the vehicle hook and game-sound slots added in 0.9.0 (loader API 4).
- Singleplayer.

## Install
This repository is the source. Built release zips can be added on GitHub later.

1. Close the game.
2. After building (see below), copy the built `vehicles` folder into `C:\EdenMods\mods\` for the regular 1.11 game, so you have `C:\EdenMods\mods\vehicles\mod.json`.
3. There is no separate 1.11d beta build of this mod.
4. Start the game with EdenModLoader **0.9.6 or newer** and press F8 to confirm the mod is listed and on.

## Build
You need JDK 17+, a local copy of the game jar (not included, do not add it to this repository) and `EdenModLoader.jar` 0.9.6+. See `build.sh`.

## Settings
Edit `vehicles.properties` in the mod folder, then type `/vehicles reload` in the chat. You can change:
- top speed, acceleration and steering of each vehicle
- the engine sounds, the speed readout and floating on water (on/off)
- seat height, if you sit too high or too low

`/vehicles` shows the current state.

## Notes
- While Photo Mode's free camera is active, the speed readout is hidden.
- Switched off in the F8 menu, the vehicles stay in your world and drive like the standard rover, with its sound.
- Uninstall: first empty and pick up your vehicles in game (to get the materials and your cargo back), then delete the `vehicles` folder.

Unofficial community project for Eden Crafters. Not affiliated with, endorsed by or supported by Osaris Games.
